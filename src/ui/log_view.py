"""Operator view of the interaction log (US-13 View the interaction log, CHUNKY-222).

Added by zehranur for CHUNKY-222.

A separate Streamlit app for the operator at the EGM information technologies unit, so that the
drivers' chat page has no link to it. It reads the log written by chunky.interaction_log, which
holds only masked questions and answers (ID and plate numbers, AD-10) and no session or user id.

    streamlit run src/ui/log_view.py --server.port 8502

Acceptance criteria covered: the list with date, masked question, outcome and articles (AC1,
TC-13-1), the outcome filter (AC2, TC-13-2), the date filter (AC3, TC-13-3).
"""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # src/, as in app.py
from chunky.interaction_log import filter_turns, read_turns, turn_date  # noqa: E402

LABELS = {"answered": "Cevaplandı", "declined": "Reddedildi", "error": "Hata"}
ERRORS = {"timeout": "zaman aşımı", "error": "sistem hatası"}

st.set_page_config(page_title="Etkileşim günlüğü", page_icon="📋", layout="wide")
st.title("Etkileşim günlüğü")
st.caption("Sorular ve cevaplar maskelenmiş olarak tutulur (TC kimlik ve plaka numarası). "
           "Kayıtlar bir kullanıcıya ya da bir sohbete bağlanmaz.")

turns = read_turns()
if not turns:
    st.info("Henüz kayıt yok. Sohbet sayfasında sorulan her soru buraya eklenir.")
    st.stop()

# --- filters (AC2, AC3) ---
days = [turn_date(t) for t in turns]
first, last = min(days), max(days)
c1, c2 = st.columns(2)
period = c1.date_input("Tarih aralığı", value=(first, last), format="DD.MM.YYYY")
# While the operator is still picking, date_input returns one day; that day is used as both ends.
if isinstance(period, (list, tuple)):
    start, end = (period[0], period[-1]) if period else (first, last)
else:
    start = end = period
picked = c2.multiselect("Sonuç", list(LABELS), default=list(LABELS), format_func=LABELS.get)

shown = filter_turns(turns, start=start, end=end, outcomes=picked)
in_period = filter_turns(turns, start=start, end=end)

# --- counts of the period ---
m = st.columns(4)
m[0].metric("Toplam", len(in_period))
for col, key in zip(m[1:], LABELS):
    col.metric(LABELS[key], sum(t["outcome"] == key for t in in_period))

# --- list (AC1), newest first ---
shown = sorted(shown, key=lambda t: t["ts"], reverse=True)
st.subheader(f"{len(shown)} kayıt")
if not shown:
    st.write("Bu filtrelerle kayıt yok.")
    st.stop()

st.dataframe(
    [{
        "Tarih": t["ts"][:16].replace("T", " "),
        "Soru (maskeli)": t["question"],
        "Sonuç": LABELS.get(t["outcome"], t["outcome"]),
        "Maddeler": ", ".join(t.get("articles") or []) or "–",
        "Süre (sn)": t.get("seconds"),
    } for t in shown],
    hide_index=True,
    use_container_width=True,
)

# --- answers: the answer holds Markdown (tables, bold), so it is drawn with st.markdown ---
st.subheader("Cevaplar")
for t in shown:
    title = f'{t["ts"][:16].replace("T", " ")} · {LABELS.get(t["outcome"], t["outcome"])} · {t["question"][:80]}'
    with st.expander(title):
        if t.get("answer"):
            st.markdown(t["answer"])
        else:
            st.write(f'Cevap yok ({ERRORS.get(t.get("error_type"), t.get("error_type") or "bilinmiyor")}).')
