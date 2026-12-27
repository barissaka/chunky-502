# Chunky — Turkish traffic rules and penalties assistant

**DI 502 Data Informatics Project · METU Informatics Institute · Fall 2026 · Team Chunky**

Chunky answers questions in Turkish about road-traffic rules, procedures and penalties, and cites the articles (*madde*) of the legislation it used. It takes follow-up questions in the same chat (US-03), and when a missing detail changes the answer it asks for it or states an assumption (US-12). It is a retrieval-augmented generation (RAG) system over six legal texts (Kanun 2918 and five regulations), running on a team laptop or on [Google Cloud Run](#cloud-deployment-google-cloud-run). The system embeds the texts locally with bge-m3 and generates answers with an open-weight model (gpt-oss-120b) served by Google Cloud Vertex AI. When a question is outside the texts it gives a fixed decline reply; in the final evaluation it did so for 8.3 of 10 out-of-scope questions ([E16](Markdown%20Template/12-experiment-cards/E16-final-evaluation.md)).

Team: see [Team Members](Markdown%20Template/02-team-members.md). Project documentation lives in this repository as Markdown and is mirrored to Confluence on every push to `main`.

## Status

| Sprint | Dates | State |
|---|---|---|
| Sprint 1 | until 27 Oct 2026 | project canvas, user stories, system design v1 |
| Sprint 2 | 28 Oct – 18 Nov | baseline retrieval, evaluation set, first experiment |
| Sprint 3 | 18 Nov – 9 Dec | full pipeline and beta; better retrieval, citations and speed than the baseline, Objective 2 not met (E12) |
| Sprint 4 | 9 – 30 Dec | final product, final evaluation, pilot and demo; 35 of 50 test cases and 7 of 13 stories pass; 15.0 of 30 test questions correct on average (target 24, not met; [E16](Markdown%20Template/12-experiment-cards/E16-final-evaluation.md)) |

Sprint 2 adds the baseline pipeline: text extraction, chunking, the index and answering with citations (see [Reproducing the Sprint 2 baseline](#reproducing-the-sprint-2-baseline)). Sprint 3 adds the chat interface on the pipeline, the decline reply for questions outside the six texts, experiment tracking in W&B and one-hop reference expansion (see [Running the assistant](#running-the-assistant-full-pipeline)). Sprint 4 adds follow-up questions, the interaction log with its operator view, the sample mode and the optional Cloud Run deployment, and closes with the final evaluation against the baseline ([E16](Markdown%20Template/12-experiment-cards/E16-final-evaluation.md)), the story tests ([results](docs/testing/test-cases-v2.md#final-results)) and the pilot with 13 participants ([E17](Markdown%20Template/12-experiment-cards/E17-pilot-test.md)).

## Repository layout

```
Markdown Template/          project documentation (synced to Confluence)
  03-project-canvas/        charter: summary, milestones, risks, release plan
  04-sprint-1/ 05-sprint-2/ 07-sprint-3/ 08-sprint-4/  sprint README, technical summary, retrospective, review pages
  06-user-stories/          user story maps and epic requirements
  10-software-bill-of-materials.md
  11-datasheets/            third-party dataset register, dataset and Q&A reports
  11-system-architecture-design-document.md
  12-experiment-cards/      one card per experiment; README is the index
config/rag.yaml             product configuration: chunking, models, top-k, prompt variant
prompts/                    answer prompts, one version per file (never edited in place); the long-context baseline prompt is in tests/baseline/LLM_Baseline/prompts/ and the judge rubrics in tests/baseline/eval.py
data/                       source texts (Word), clean texts and article chunks (see datasheets)
  sample/                   small fixture of the sample mode (precomputed embeddings)
src/                        application code (indexer, retriever, query guard, UI)
tests/                      pytest tests
notebooks/                  experiment notebooks, one or two per experiment card
docs/
  spikes/                   research spikes
  eval/                     evaluation results per sprint
  backlog/                  Jira exports
  testing/                  test cases and final results (test-cases-v2.md), acceptance tests, privacy review, screenshots
  pilot/                    pilot protocol, survey, participants and results (D10)
  images/                   architecture diagrams, interface screenshots, burndown charts
requirements.txt            Python dependencies (pinned from Sprint 2)
Dockerfile                  image of the chat page for Google Cloud Run
requirements-eval.txt       evaluation only: deepeval for the LLM judge of tests/baseline/eval.py
requirements-sample.txt     sample mode only: the few packages of the check without a language model
```

## Quick check without a language model (sample mode)

Checks on Windows, macOS or Linux that the project installs and that retrieval works. It needs Python 3.12 and Git, but no Google Cloud account, no GPU and no model download: the embeddings of 20 articles and of the first 3 questions of the [evaluation set](docs/eval/eval-set-v2.csv) are already computed, in [`data/sample/`](data/sample/).

macOS / Linux:

```bash
git clone https://github.com/barissaka/chunky-502.git
cd chunky-502
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-sample.txt
pip install -e . --no-deps
python -m chunky.ask --sample --no-llm
```

Windows (PowerShell): the same commands, with `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` in place of the third and fourth.

The last command builds a small vector store from the fixture (`index/sample/`) and searches it with the retrieval code and settings of the full system. For each question it prints the retrieved articles with their similarity scores and the prompt that would be sent to the language model. No model is called. The article each question should retrieve first:

| Question | Expected first article |
|---|---|
| S02 "Hususi otomobilim ilk muayeneye ne zaman girer, sonra hangi sıklıkla muayene olması gerekir?" | `MUAYENE-m14` |
| S04 "Araçta bulundurulması zorunlu ilk yardım malzemeleri nelerdir?" | `SAĞLIK-m10` |
| S05 "E-skuterde hangi ışık ve ses donanımının bulunması zorunludur?" | `SKUTER-m5` |

The summary at the end of the output shows `OK` for each question that matches the table.

With the full setup ([next section](#running-the-assistant-full-pipeline), steps 1 and 3), `--no-llm` shows the same for any question on the full index: `python -m chunky.ask --no-llm "Kırmızı ışıkta geçmenin cezası ne kadar?"`. Without `--no-llm` the command also calls the language model and prints the answer.

## Running the assistant (full pipeline)

All components run as one pipeline on one laptop; only the answer model is hosted (Google Cloud Vertex AI).

Requirements: the [RAG development environment](#rag-development-environment-windows) below (Windows, Python 3.12, `.venv`), the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install), and about 5 GB of free disk space for the embedding model; no GPU is needed. The answer model needs a Google Cloud project: the team's project `di502-rag-chatbot` (ask the team for access), or your own project with the Vertex AI API and the gpt-oss-120b model enabled, set as `generation.project` (and `generation.location`) in `config/rag.yaml` and in step 2 below. Then:

```powershell
# 1. Dependencies (pinned) and the project package
pip install -r requirements.txt
pip install -e . --no-deps

# 2. Google Cloud login, once per laptop (no API key is stored)
gcloud auth application-default login
gcloud auth application-default set-quota-project di502-rag-chatbot

# 3. Build the index once (about 6 minutes on CPU; the first run downloads bge-m3)
python -m chunky.index

# 4. Start the chat interface; it opens at http://localhost:8501
cd src\ui
pip install -r requirements.txt
python -m streamlit run app.py
```

Each question goes through the same steps in the interface and in the evaluation notebooks (`answer()` in `src/chunky/answer.py`):

1. **Retrieval:** bge-m3 hybrid search (dense + 0.3 × sparse) returns the top 8 articles.
2. **Reference expansion:** the articles that the retrieved ones refer to by number are added after them (AD-15).
3. **Answer:** gpt-oss-120b answers in Turkish from these articles only and cites them, or gives the fixed decline reply when the six texts do not cover the question (US-06). When a missing detail (for example the vehicle or road type) changes the answer, it asks one clarifying question with its options instead; the user's reply is searched together with the question and answered (US-12, prompt `answer_v5`). Known limit: if the user replies "bilmiyorum" (I don't know), the assistant asks again instead of assuming the usual case (TC-12-5, 6 of 6 tries).
4. **Citation check:** cited articles that were not given to the model are reported as unknown citations.

All settings are in `config/rag.yaml`; there are no settings in the interface.

The page opens at http://localhost:8501. The first question takes about a minute longer because the embedding model is loaded into memory. Run the last command from `src\ui` so the theme in `src/ui/.streamlit/config.toml` is applied, and stop the interface with `Ctrl+C`. If `CHUNKY_API_URL` is set in `src/ui/.env` (copy `.env.example`), the interface sends questions to a `/ask` service instead.

Each question and answer is written, with ID and plate numbers masked, to the interaction log `logs/interaction-log.jsonl` (US-13; the folder is in `.gitignore`).

![Chat page, Sprint 3: a speeding question without the road type gets one clarifying question with its options](docs/images/ui-answer-sprint3_1.png)

![Chat page, Sprint 3: the answer to the user's reply, with the fine, the licence suspension and the cited articles](docs/images/ui-answer-sprint3_2.png)

Experiments of Sprint 3: `notebooks/09_reranker_experiment.ipynb` (E4), `10_reference_expansion.ipynb` and `11_reference_expansion_answers.ipynb` (E5), `12_clarifying_question_experiment.ipynb` and `13_decline_regression_v5.ipynb` (E6); results in the [experiment cards](Markdown%20Template/12-experiment-cards/README.md) and the [technical summary](Markdown%20Template/07-sprint-3/01-review-committee-technical-summary.md).

Experiments of Sprint 4: `19_retrieval_grid.ipynb` and `20_retrieval_grid_answers.ipynb` (E13, more articles per question), `21_answer_v7.ipynb` and `22_answer_v8.ipynb` (E14, new answer prompts), `src/run_stress.py` and `src/check_prompt_declines.py` (E15, everyday wording and `answer_v9`); E13–E15 were tried and not adopted, so the configuration above stayed. The final measurement is `src/run_testset.py` (E16: the Sprint 2 baseline against this pipeline on the 40 test questions, 3 runs each).

### Operator log view (US-13)

The operator sees the interaction log in a separate page, with date and outcome filters. Start it in a second terminal, on its own port, while the chat page runs:

```powershell
cd src\ui
python -m streamlit run log_view.py --server.port 8502
```

It opens at http://localhost:8502. If the port is taken ("Port 8502 is not available"), use another one, for example `--server.port 8503`.

### Scoring answers with the LLM judge

`tests/baseline/eval.py` scores answers with an LLM judge (Claude Opus 5.5 through DeepEval GEval; rubric v1 or v2). It needs the packages of `requirements-eval.txt`, installed after `requirements.txt`, and an Anthropic API key in the environment:

```bash
pip install -r requirements-eval.txt
export ANTHROPIC_API_KEY=...   # in the terminal only, never in a file of the repository
```

`pip check` then reports a `click` version conflict with `huggingface-hub` (see `requirements-eval.txt`); the pipeline and the judge ran in the same `.venv` without errors on 23 Dec 2026.

### Reproducing the Sprint 2 baseline

After steps 1–3 above, run `notebooks/04_index_check.ipynb` (index and retrieval checks) and `notebooks/05_answer_check.ipynb` (answers the 10 trial questions and writes the results to `docs/eval/runs/`, also in the format of the team's `eval.py`). The baseline settings and results are in [E1](Markdown%20Template/12-experiment-cards/E1-baseline.md); prompts are in `prompts/`.

Notes:
- On Linux, install the CPU build of PyTorch first (`pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`); on Windows and macOS the default wheel is fine.
- If Windows reports *"An Application Control policy has blocked this file"* (`WinError 4551`) when a package is imported or run, Windows Application Control (Smart App Control) on that computer is blocking the package. It is a setting of each computer, not of this project: see Windows Security > App & browser control > Smart App Control. AD-06 in the [design document](Markdown%20Template/11-system-architecture-design-document.md) explains why `FlagEmbedding` and `qdrant-client` were dropped for this reason.

## Cloud deployment (Google Cloud Run)

The chat page can also run on Google Cloud Run (EN-13, [CHUNKY-141](https://chunky-502.atlassian.net/browse/CHUNKY-141)). It is the same pipeline with the same `config/rag.yaml`; no application code is different.

| Part | Where it runs |
|---|---|
| Chat page, masking, retrieval (bge-m3 and the index) | Cloud Run service `chunky`, one container, `us-central1` |
| Image build and storage | Cloud Build, Artifact Registry repository `chunky` |
| Answer model (gpt-oss-120b) | Vertex AI, called with the service account `chunky-run`; no API key |
| Interaction log (US-13) | Cloud Storage bucket `di502-chunky-logs`, private; ID and plate numbers are masked |

The [Dockerfile](Dockerfile) puts the code, the embedding model and the index into one image. Docker is not needed on the laptop: Cloud Build builds the image. You need the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) and access to the project. Run the commands from the repository root; each one is a single line. Use CMD: PowerShell splits the arguments that contain a comma.

### First-time setup (done once per project)

Granting roles needs the project owner or a similar role.

```bat
gcloud auth login
gcloud config set project di502-rag-chatbot
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
gcloud artifacts repositories create chunky --repository-format=docker --location=us-central1
gcloud iam service-accounts create chunky-run
gcloud projects add-iam-policy-binding di502-rag-chatbot --member=serviceAccount:chunky-run@di502-rag-chatbot.iam.gserviceaccount.com --role=roles/aiplatform.user
gcloud storage buckets create gs://di502-chunky-logs --location=us-central1 --uniform-bucket-level-access --public-access-prevention
gcloud storage buckets add-iam-policy-binding gs://di502-chunky-logs --member=serviceAccount:chunky-run@di502-rag-chatbot.iam.gserviceaccount.com --role=roles/storage.objectUser
```

### Build and deploy a version

Use a new tag (`v2`, `v3`, ...) for each version. Indexing alone took about 36 minutes on Cloud Build, so do not leave a new version to the day of the demo.

```bat
gcloud builds submit --timeout=7200 --tag us-central1-docker.pkg.dev/di502-rag-chatbot/chunky/app:v2
gcloud run deploy chunky --image us-central1-docker.pkg.dev/di502-rag-chatbot/chunky/app:v2 --region us-central1 --service-account chunky-run@di502-rag-chatbot.iam.gserviceaccount.com --cpu 2 --memory 8Gi --min-instances 0 --max-instances 1 --timeout 3600 --cpu-boost --execution-environment gen2 --add-volume name=logs,type=cloud-storage,bucket=di502-chunky-logs --add-volume-mount volume=logs,mount-path=/mnt/logs --set-env-vars CHUNKY_LOG_PATH=/mnt/logs/interaction-log.jsonl --no-allow-unauthenticated
```

A merge to `main` does not change the running service; it changes only when a new image is built and deployed.

### Open the page

The service is private. A member with the role `roles/run.invoker` opens it through a proxy, at http://localhost:8090:

```bat
gcloud run services proxy chunky --region us-central1 --project di502-rag-chatbot --port 8090
```

For the demo, open the web address to everyone, and close it again afterwards:

```bat
gcloud run services describe chunky --region us-central1 --format="value(status.url)"
gcloud run services add-iam-policy-binding chunky --region us-central1 --member=allUsers --role=roles/run.invoker
gcloud run services remove-iam-policy-binding chunky --region us-central1 --member=allUsers --role=roles/run.invoker
```

The first visit after an idle period waits until the embedding model is loaded, so open the page some minutes before a demo.

### Read the log

```bat
gcloud storage cat gs://di502-chunky-logs/interaction-log.jsonl
```

To use the [operator log view](#operator-log-view-us-13), copy the file to the default log path first: `gcloud storage cp gs://di502-chunky-logs/interaction-log.jsonl logs/interaction-log.jsonl` (this replaces the local log).

### Cost

The service stops when nobody uses it, but **an open browser tab keeps it running and is billed**, about 0.25 USD per hour with these settings (list prices, December 2026). Close the tab after use. The team's limit is 10 USD; set a budget alert in Billing > Budgets, which warns but does not stop the spending. To remove the service: `gcloud run services delete chunky --region us-central1`.

## Replacing a text of the document set (US-05)

The assistant answers only from the six texts listed in `data/legal/documents.yaml` (D1); the page shows them with their official links and retrieval dates (US-05, [CHUNKY-138](https://chunky-502.atlassian.net/browse/CHUNKY-138)). When mevzuat.gov.tr publishes a newer consolidated version of one of them:

1. Download the new Word version from the `source_url` of the text and save it as `.docx` over the old file in `data/legal/word/` (same file name).
2. In `data/legal/documents.yaml`, update `accessed` (the download date), `latest_amendment` and `version_date` of that text. Do not add a text that is not one of the six.
3. Rebuild the clean text, the chunks and the index:

   ```powershell
   python -m chunky.extract   # data/legal/word/*.docx -> data/clean/*.txt
   python -m chunky.chunk     # data/clean/*.txt + documents.yaml -> data/chunks/chunks.jsonl
   python -m chunky.index     # chunks.jsonl -> index/bge-m3/ (about 6 minutes on CPU)
   ```

4. Run `python -m pytest -m "unit or integration"`: `test_data_files.py` checks that the index holds exactly the current chunk file and only the six listed texts.
5. Restart the interface (or the `/ask` service), which is the next deployment: from then on answers use the new version and the page shows the new retrieval date.

Test of this path (TC-05-4, [CHUNKY-203](https://chunky-502.atlassian.net/browse/CHUNKY-203)): change one number in `data/clean/06_elektrikli_skuter.txt`, run steps 3 (`chunk` and `index` only) and 5, ask a question about that number and check that the answer gives the changed number; then restore the file with `git checkout data/clean data/chunks` and rebuild the index.

## Running the tests

The automated tests are in `tests/` and run with pytest (installed by `pip install -r requirements.txt`). They call no model and need no index or Google Cloud login.

```powershell
python -m pytest tests
```

`tests/test_guard.py` checks the decline path (US-06): the code that recognises the fixed out-of-scope reply and the no-advice notice, and that the prompt set in `config/rag.yaml` contains both sentences. Whether the model declines the right questions is measured in `notebooks/06_decline_check.ipynb`.

## Tracking experiments (W&B)

Experiment runs are tracked in Weights & Biases: team `chunky-502`, project `chunky-rag` (https://forge.coreweave.com/wandb/chunky-502/chunky-rag). Each member logs in once per laptop with their own API key, created at https://forge.coreweave.com/wandb/authorize:

```powershell
wandb login
```

The key is stored in your user folder (`_netrc`), never in the repository. `wandb` keeps local copies of the runs in `wandb/`, which is not committed.

## Where to look

- **What we are building and why:** [Project Executive Summary](Markdown%20Template/03-project-canvas/01-project-executive-summary.md)
- **How it is built:** [System Architecture Design Document](Markdown%20Template/11-system-architecture-design-document.md)
- **What has been tried:** [Experiment Cards](Markdown%20Template/12-experiment-cards/README.md)
- **Final evaluation:** [E16, baseline against the final pipeline](Markdown%20Template/12-experiment-cards/E16-final-evaluation.md)
- **Test results:** [test cases and final results](docs/testing/test-cases-v2.md#final-results)
- **Pilot (D10):** [E17, pilot test with 13 participants](Markdown%20Template/12-experiment-cards/E17-pilot-test.md)
- **Where the data comes from:** [Datasheets](Markdown%20Template/11-datasheets/README.md)
- **Sprint reports:** [Sprint 1](Markdown%20Template/04-sprint-1/README.md), [Sprint 2](Markdown%20Template/05-sprint-2/README.md), [Sprint 3](Markdown%20Template/07-sprint-3/README.md) ([technical summary](Markdown%20Template/07-sprint-3/01-review-committee-technical-summary.md)), [Sprint 4](Markdown%20Template/08-sprint-4/README.md)
- **Confluence:** https://chunky-502.atlassian.net
- **Jira backlog (project key CHUNKY):** https://chunky-502.atlassian.net/jira/software/projects/CHUNKY/boards/1/backlog
- **Course repository and templates:** https://github.com/volgasezen/di502

## Working agreements

- Documentation is Markdown in this repository; Confluence is a mirror, edited only here.
- One branch per feature, named after the Jira issue (e.g. `CHUNKY-12-query-guard`); commit messages start with the issue key; merged into `main` with `--no-ff`.
- Parameters live in `config/rag.yaml`; experiment parameter spaces live in the experiment cards and W&B.

## RAG development environment (Windows)

Requirements: Git, Python 3.12, and VS Code with the Python and Jupyter extensions.

```powershell
git clone https://github.com/barissaka/chunky-502.git
cd chunky-502
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

If `Activate.ps1` fails with "running scripts is disabled on this system", run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

Notebook outputs are committed, so that reviewers can see the results without running the notebooks. If you ran `nbstripout --install` in an earlier sprint, run `nbstripout --uninstall` once in your clone; otherwise your commits still remove the outputs.

In notebooks, select `.venv` as the kernel. To check the setup, run `notebooks/00_setup_check.ipynb`.
