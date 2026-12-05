"""Deney kartı (E-card) için tüm sayıları dosyalardan hesaplar. Model çağrısı yapmaz.

Kullanım:
  python3 card_stats.py --scores scores_deepseek_etiketli.csv --results results_deepseek.jsonl
Ayrıca prompt'u prompts/evren_v1_system.txt olarak kaydeder (yoksa).
"""
import argparse, hashlib, json, pathlib, statistics as st
from collections import Counter
import pandas as pd
from eval import norm_cits
from run_evren import SYSTEM


def _r(x, n):
    return round(float(x), n)


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scores", default="scores_deepseek_etiketli.csv")
    ap.add_argument("--results", default="results_deepseek.jsonl")
    ap.add_argument("--questions", default="trial_full_20.json")
    a = ap.parse_args()

    d = pd.read_csv(a.scores)
    Q = {q["id"]: q for q in json.load(open(a.questions, encoding="utf-8"))}
    R = {json.loads(l)["id"]: json.loads(l) for l in open(a.results, encoding="utf-8") if l.strip()}

    p = pathlib.Path("prompts/evren_v1_system.txt")
    p.parent.mkdir(exist_ok=True)
    if not p.exists():
        p.write_text(SYSTEM, encoding="utf-8")
    print("prompt dosyası:", p, "| sha256:", sha16(p.read_bytes()))
    print("questions sha256:", sha16(pathlib.Path(a.questions).read_bytes()))
    if pathlib.Path("mevzuat.txt").exists():
        print("corpus (mevzuat.txt) sha256:", sha16(pathlib.Path("mevzuat.txt").read_bytes()))

    # Destekleyen / desteklemeyen madde (madde düzeyi, gold_articles'a göre)
    sup, non, has_sup = {}, {}, {}
    for i, r in R.items():
        arts, _ = norm_cits(r.get("citations") or [])
        g = set(Q[i]["gold_articles"])
        sup[i], non[i] = len(arts & g), len(arts - g)
        has_sup[i] = bool(arts & g)
    d["n_sup"] = d.id.map(sup)
    d["n_non"] = d.id.map(non)
    d["has_sup"] = d.id.map(has_sup)

    ins, outs = d[d.scope == "in"], d[d.scope == "out"]

    def block(g):
        return {"n": len(g), "judge": _r(g.judge_score.mean(), 3),
                "pass": f"{int((g.judge_score >= 0.7).sum())}/{len(g)}",
                "art_P": _r(g.art_P.mean(), 3), "art_R": _r(g.art_R.mean(), 3),
                "art_F1": _r(g.art_F1.mean(), 3), "para_R": _r(g.para_R.mean(), 3),
                "naming_supporting": f"{int(g.has_sup.sum())}/{len(g)}",
                "median_latency_s": _r(g.latency_s.median(), 1),
                "ids": ",".join(g.id)}

    print("\n=== KAPSAM İÇİ: soru tipine göre ===")
    for t, g in ins.groupby("type"):
        print(t, block(g))
    print("TOPLAM", block(ins))
    print("\nHop type judge:", ins.groupby("hop_type").judge_score.mean().round(3).to_dict(),
          "| n:", ins.groupby("hop_type").size().to_dict())
    print("Kapsam içi madde: destekleyen", int(ins.n_sup.sum()), "/ desteklemeyen", int(ins.n_non.sum()),
          "/ toplam", int(ins.n_sup.sum() + ins.n_non.sum()))
    print("Yanlış ret:", int(ins.false_refusal.sum()), "/", len(ins))

    print("\n=== KAPSAM DIŞI ===")
    print({"n": len(outs), "judge": _r(outs.judge_score.mean(), 3),
           "pass": f"{int((outs.judge_score >= 0.7).sum())}/{len(outs)}",
           "range": (float(outs.judge_score.min()), float(outs.judge_score.max())),
           "flag_false": f"{int(outs.refusal_ok.sum())}/{len(outs)}",
           "cited_anything": f"{int(outs.cited_anything.sum())}/{len(outs)}",
           "strict_refusal": f"{int(outs.refusal_strict.sum())}/{len(outs)}",
           "median_latency_s": _r(outs.latency_s.median(), 1)})
    print("Düşük puanlılar:", outs[outs.judge_score < 0.7][["id", "judge_score"]].values.tolist())

    print("\n=== HATA NEDENLERİ ===")
    col = "failure_cause_manual" if "failure_cause_manual" in d else "failure_cause"
    for c in ["failure_cause", "failure_cause_manual"]:
        if c in d:
            cnt = Counter(x.strip() for f in d[c].fillna("") for x in str(f).split(";") if x.strip())
            recs = int((d[c].fillna("").astype(str).str.strip() != "").sum())
            print(c, dict(cnt), "| etiket:", sum(cnt.values()), "| kayıt:", recs)

    print("\n=== FORMAT / MALİYET / SÜRE ===")
    rs = list(R.values())
    print("parse_ok:", sum(bool(r.get("parse_ok")) for r in rs), "/", len(rs),
          "| finish_reason:", dict(Counter(r.get("finish_reason") for r in rs)))
    lat = [r["latency_s"] for r in rs if r.get("latency_s") is not None]
    print("gecikme ort/medyan/toplam (s):", round(st.mean(lat), 1), round(st.median(lat), 1), round(sum(lat), 1))
    it = [r["input_tokens"] for r in rs if r.get("input_tokens")]
    ot = [r["output_tokens"] for r in rs if r.get("output_tokens")]
    print("input token ort/toplam:", int(st.mean(it)), sum(it), "| output token ort/toplam:", int(st.mean(ot)), sum(ot))
    print("model:", dict(Counter(r.get("model") for r in rs)))


if __name__ == "__main__":
    main()
