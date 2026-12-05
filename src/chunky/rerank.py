"""Reranking: re-order the articles that hybrid retrieval returned, with a cross-encoder or an LLM reranker.

Two model families are supported, both run locally on the CPU with transformers:
- cross-encoders such as BAAI/bge-reranker-v2-m3: the model reads (question, article) and returns one relevance logit;
- Qwen3-Reranker models: a small causal LM is asked whether the article answers the question, and the
  probability of "yes" is the score.

Usage (experiment E4, notebooks/08_reranker_experiment.ipynb):
    reranker = Reranker("BAAI/bge-reranker-v2-m3", revision, max_length=1024)
    candidates = search(question, embedder, index, k=30, sparse_weight=0.3)
    top = reranker.rerank(question, candidates, k=5)
"""

import time

import torch
from transformers import AutoModelForCausalLM, AutoModelForSequenceClassification, AutoTokenizer

# Task description given to Qwen3-Reranker models (the model card recommends an English instruction).
QWEN_INSTRUCTION = "Given a question about Turkish traffic law, judge whether the legal article answers it"
_QWEN_PREFIX = (
    "<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct "
    'provided. Note that the answer can only be "yes" or "no".<|im_end|>\n<|im_start|>user\n'
)
_QWEN_SUFFIX = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


def order_by_scores(hits, scores, k):
    """Sort retrieval hits by new scores and keep the best k.

    Args:
        hits (list[tuple[float, dict]]): (retrieval score, chunk payload) pairs from index.search.
        scores (list[float]): one reranker score per hit, in the same order as hits.
        k (int): number of hits to keep.

    Returns:
        list[tuple[float, dict]]: (reranker score, chunk payload) pairs, highest score first. Ties keep the
        retrieval order, so equal scores do not change the ranking.
    """
    if len(hits) != len(scores):
        raise ValueError(f"{len(hits)} hits but {len(scores)} scores")
    order = sorted(range(len(hits)), key=lambda i: -scores[i])  # sorted() is stable: ties keep retrieval order
    return [(float(scores[i]), hits[i][1]) for i in order[:k]]


class Reranker:
    """A local reranker model that scores (question, article text) pairs.

    Args:
        model_name (str): Hugging Face model ID, e.g. "BAAI/bge-reranker-v2-m3" or "Qwen/Qwen3-Reranker-0.6B".
        revision (str | None): pinned Hugging Face commit; None loads the latest revision.
        max_length (int): token limit of one (question, article) pair; longer articles are truncated.
        batch_size (int): pairs scored together in one forward pass.
    """

    def __init__(self, model_name, revision=None, max_length=1024, batch_size=8):
        self.model_name = model_name
        self.max_length = max_length
        self.batch_size = batch_size
        self.is_qwen = "qwen3-reranker" in model_name.lower()
        if self.is_qwen:
            self.tok = AutoTokenizer.from_pretrained(model_name, revision=revision, padding_side="left")
            self.model = AutoModelForCausalLM.from_pretrained(model_name, revision=revision).eval()
            self.yes_id = self.tok.convert_tokens_to_ids("yes")
            self.no_id = self.tok.convert_tokens_to_ids("no")
        else:
            self.tok = AutoTokenizer.from_pretrained(model_name, revision=revision)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_name, revision=revision).eval()
        # The commit actually loaded, recorded with every run so that results can be traced to a model version.
        self.revision = getattr(self.model.config, "_commit_hash", None) or revision

    @torch.no_grad()
    def score(self, question, texts):
        """Score each text for how well it answers the question.

        Args:
            question (str): the user's question.
            texts (list[str]): article texts.

        Returns:
            list[float]: one score per text, higher is more relevant. Cross-encoders return a logit;
            Qwen3-Reranker returns the probability of "yes" (0 to 1).
        """
        scores = []
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start:start + self.batch_size]
            scores.extend(self._score_qwen(question, batch) if self.is_qwen else self._score_cross(question, batch))
        return scores

    def _score_cross(self, question, texts):
        """Cross-encoder scores for one batch.

        Args:
            question (str): the user's question.
            texts (list[str]): article texts of the batch.

        Returns:
            list[float]: relevance logits.
        """
        x = self.tok([question] * len(texts), texts, padding=True, truncation="only_second",
                     max_length=self.max_length, return_tensors="pt")
        return self.model(**x).logits.view(-1).float().tolist()

    def _score_qwen(self, question, texts):
        """Qwen3-Reranker scores for one batch, following the prompt format of its model card.

        Args:
            question (str): the user's question.
            texts (list[str]): article texts of the batch.

        Returns:
            list[float]: probability that the answer to "does the document meet the requirement" is "yes".
        """
        prefix = self.tok(_QWEN_PREFIX, add_special_tokens=False)["input_ids"]
        suffix = self.tok(_QWEN_SUFFIX, add_special_tokens=False)["input_ids"]
        body_limit = self.max_length - len(prefix) - len(suffix)
        pairs = [f"<Instruct>: {QWEN_INSTRUCTION}\n<Query>: {question}\n<Document>: {t}" for t in texts]
        bodies = self.tok(pairs, add_special_tokens=False, truncation=True, max_length=body_limit)["input_ids"]
        x = self.tok.pad({"input_ids": [prefix + b + suffix for b in bodies]}, padding=True, return_tensors="pt")
        logits = self.model(**x).logits[:, -1, :]  # left padding: the last position is the answer token
        yes_no = torch.stack([logits[:, self.no_id], logits[:, self.yes_id]], dim=1)
        return torch.softmax(yes_no.float(), dim=1)[:, 1].tolist()

    def rerank(self, question, hits, k):
        """Re-order retrieval hits by reranker score and keep the best k.

        Args:
            question (str): the user's question.
            hits (list[tuple[float, dict]]): candidates from index.search, each payload with a "text" field.
            k (int): number of articles to keep.

        Returns:
            tuple[list[tuple[float, dict]], float]: the kept (reranker score, payload) pairs, highest first,
            and the seconds spent on scoring.
        """
        start = time.time()
        scores = self.score(question, [c["text"] for _, c in hits])
        return order_by_scores(hits, scores, k), round(time.time() - start, 2)
