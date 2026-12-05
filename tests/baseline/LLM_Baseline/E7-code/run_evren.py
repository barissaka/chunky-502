"""Evren'deki bir modele 20 soruyu sorar, eval.py'nin beklediği results.jsonl'i üretir.

Kullanım:
  export EVREN_API_KEY="evren_llm_..."        # Evren panelinden alınan anahtar (X-API-Key başlığıyla gider)
  # EVREN_BASE_URL varsayılanı: https://evren-llmapi.ssyz.org.tr/v1
  python run_evren.py --list-models           # model adlarını gör
  python run_evren.py --model MODEL_ADI --questions trial_full_20.json --context mevzuat.txt
  python run_evren.py ... --only S01          # önce tek soruda dene
  python run_evren.py ... --runs 3            # her soruyu 3 kez sor (run=1,2,3)

Yalnızca standart kütüphane kullanır (ek paket gerekmez).
Aynı --out dosyasına tekrar çalıştırılırsa, biten (run, id) çiftlerini atlar.
"""
import argparse, json, os, pathlib, re, time, urllib.request, urllib.error

SYSTEM = """Sen Türk trafik mevzuatı hakkında soru cevaplayan bir asistansın.
YALNIZCA aşağıda verilen mevzuat metinlerine dayanarak cevap ver; metinlerde olmayan bilgi ekleme.

Kurallar:
- Cevabında dayandığın her hükmü atıf olarak ver. Atıf biçimi: "BELGE madde/fıkra",
  belge kodları: KTK, KTY, MUAYENE, KURS, SAĞLIK, SKUTER. Örnekler: "KTK 48/5", "SAĞLIK 9/2(c)", "KTY Ek-1".
- İki metin çelişiyorsa ikisini de belirt ve her birine atıf ver.
- Soru belirsizse olasılıkları ayrı ayrı açıkla, tek bir varsayım yapma.
- Soru metinlerin kapsamı dışındaysa: yalnızca bu konunun metinlerde düzenlenmediğini söyle;
  atıf, ilgili madde listesi, tavsiye veya yönlendirme ekleme; "citations" boş liste, "in_scope" false olsun.

Çıktın YALNIZCA şu JSON nesnesi olsun, başka hiçbir şey yazma:
{"answer": "cevap metni", "citations": ["KTK 48/5", "..."], "in_scope": true}
"""


AUTH_STYLE = "x-api-key"  # Evren: "X-API-Key: evren_llm_..." ; --auth bearer ile değiştirilebilir


def auth_headers(api_key):
    h = {"Content-Type": "application/json"}
    if AUTH_STYLE == "bearer":
        h["Authorization"] = f"Bearer {api_key}"
    else:
        h["X-API-Key"] = api_key
    return h


def list_models(base_url, api_key):
    req = urllib.request.Request(base_url.rstrip("/") + "/models", headers=auth_headers(api_key))
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    for m in data.get("data", data if isinstance(data, list) else []):
        print(m.get("id") if isinstance(m, dict) else m)


def call_model(base_url, api_key, model, system, question, max_tokens, temperature, timeout):
    body = {"model": model, "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": question}]}
    if temperature is not None:
        body["temperature"] = temperature
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers=auth_headers(api_key))
    last = None
    for attempt in range(4):  # geçici hatalarda (429/5xx/zaman aşımı) yeniden dene
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode('utf-8', 'ignore')[:300]}"
            if e.code not in (408, 429, 500, 502, 503, 504):
                break
        except (urllib.error.URLError, TimeoutError) as e:
            last = str(e)
        time.sleep(2 ** attempt * 3)
    raise RuntimeError(last)


def parse_output(text):
    """Model çıktısından {"answer","citations","in_scope"} JSON'unu çıkarır."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()  # düşünme bloklarını at
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            d = json.loads(m.group(0))
            cits = d.get("citations") or []
            if isinstance(cits, str):
                cits = [cits]
            in_scope = d.get("in_scope")
            if isinstance(in_scope, str):
                in_scope = {"true": True, "false": False}.get(in_scope.strip().lower())
            return {"answer": str(d.get("answer", "")), "citations": [str(c) for c in cits],
                    "pred_in_scope": in_scope, "parse_ok": True}
        except (json.JSONDecodeError, AttributeError):
            pass
    # JSON yoksa ham metni cevap olarak sakla; eval.py format_error olarak görebilsin
    return {"answer": text, "citations": [], "pred_in_scope": None, "parse_ok": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="Evren'deki model adı (--list-models ile görülebilir)")
    ap.add_argument("--list-models", action="store_true", help="Kullanılabilir modelleri listele ve çık")
    ap.add_argument("--auth", choices=["x-api-key", "bearer"], default="x-api-key")
    ap.add_argument("--questions", default="trial_full_20.json")
    ap.add_argument("--context", default=None, help="Mevzuat metinlerinin tamamı (txt). Sistem mesajına eklenir.")
    ap.add_argument("--out", default="results.jsonl")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--only", default=None, help="virgülle ayrılmış soru ID'leri, ör. S01")
    ap.add_argument("--max-tokens", type=int, default=2000)
    ap.add_argument("--temperature", type=float, default=0.0, help="-1 verilirse hiç gönderilmez")
    ap.add_argument("--timeout", type=int, default=300)
    a = ap.parse_args()

    global AUTH_STYLE
    AUTH_STYLE = a.auth
    base_url = os.environ.get("EVREN_BASE_URL", "https://evren-llmapi.ssyz.org.tr/v1")
    api_key = os.environ.get("EVREN_API_KEY")
    if not api_key:
        raise SystemExit("EVREN_API_KEY ortam değişkenini ayarla.")
    if a.list_models:
        list_models(base_url, api_key)
        return
    if not a.model:
        raise SystemExit("--model gerekli (isimleri görmek için: --list-models)")

    system = SYSTEM
    if a.context:
        system += "\n\n=== MEVZUAT METİNLERİ ===\n" + pathlib.Path(a.context).read_text(encoding="utf-8")

    Q = json.load(open(a.questions, encoding="utf-8"))
    if a.only:
        keep = set(a.only.split(","))
        Q = [q for q in Q if q["id"] in keep]

    done = set()
    if pathlib.Path(a.out).exists():
        for l in open(a.out, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                done.add((r.get("run", 1), r["id"]))

    temp = None if a.temperature < 0 else a.temperature
    with open(a.out, "a", encoding="utf-8") as f:
        for run in range(1, a.runs + 1):
            for q in Q:
                if (run, q["id"]) in done:
                    continue
                t0 = time.time()
                try:
                    resp = call_model(base_url, api_key, a.model, system, q["question"],
                                      a.max_tokens, temp, a.timeout)
                except RuntimeError as e:
                    print(f"HATA {run} {q['id']}: {e} (atlandı, tekrar çalıştırınca denenir)")
                    continue
                latency = round(time.time() - t0, 2)
                choice = resp["choices"][0]
                rec = {"run": run, "id": q["id"], "model": a.model,
                       **parse_output(choice["message"].get("content") or ""),
                       "finish_reason": choice.get("finish_reason"),
                       "latency_s": latency,
                       "input_tokens": (resp.get("usage") or {}).get("prompt_tokens"),
                       "output_tokens": (resp.get("usage") or {}).get("completion_tokens")}
                if rec["finish_reason"] == "length":  # cevap kesildi
                    rec["parse_ok"] = False
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                print(run, q["id"], "ok" if rec["parse_ok"] else "PARSE_HATASI",
                      rec["pred_in_scope"], rec["citations"], f"{latency}s")


if __name__ == "__main__":
    main()
