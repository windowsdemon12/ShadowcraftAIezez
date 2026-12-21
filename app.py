import subprocess
import sys
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="ShadowcraftAI", page_icon="🧠", layout="centered")
st.title("🧠 ShadowcraftAI")
st.caption("Twój eksperymentalny asystent AI — wersja 0.6 Smart Upgrade.")
checkpoint = Path("checkpoints/shadowcraftai.pt")
left, right = st.columns(2)
with left:
    st.metric("Model", "Transformer 0.6")
with right:
    st.metric("Checkpoint", "Gotowy" if checkpoint.exists() else "Brak")

st.subheader("1. Trening")
st.write("Kliknij przycisk, aby nauczyć model na rozszerzonym zbiorze danych.")
if st.button("▶️ Uruchom trening", type="primary", use_container_width=True):
    try:
        with st.spinner("ShadowcraftAI uczy się..."):
            result = subprocess.run([sys.executable, "-m", "shadowcraftai.train"],
                                    capture_output=True, text=True, timeout=1800)
        if result.returncode == 0:
            st.success("Trening zakończony. Zapisano najlepszy checkpoint.")
        else:
            st.error("Trening nie powiódł się. Szczegóły poniżej.")
        st.code((result.stdout + "\n" + result.stderr)[-12000:] or "Brak komunikatu.")
    except subprocess.TimeoutExpired:
        st.error("Trening przekroczył limit czasu hostingu.")

st.divider()
st.subheader("2. Porozmawiaj z ShadowcraftAI")
prompt = st.text_input("Twoja wiadomość", value="Cześć! Kim jesteś?")
tokens = st.slider("Maksymalna długość odpowiedzi", 30, 240, 120)
if st.button("Generuj odpowiedź", use_container_width=True):
    if not checkpoint.exists():
        st.warning("Najpierw uruchom trening.")
    else:
        try:
            with st.spinner("ShadowcraftAI przygotowuje odpowiedź..."):
                result = subprocess.run(
                    [sys.executable, "-m", "shadowcraftai.generate", "--prompt", prompt,
                     "--tokens", str(tokens)],
                    capture_output=True, text=True, timeout=120)
            if result.returncode == 0:
                st.text_area("Odpowiedź ShadowcraftAI", result.stdout, height=220)
            else:
                st.error("Nie udało się wygenerować odpowiedzi.")
                st.code((result.stdout + "\n" + result.stderr)[-8000:])
        except subprocess.TimeoutExpired:
            st.error("Generowanie przekroczyło limit czasu.")
st.caption("To nadal mały model edukacyjny. Większy zbiór danych i lepszy trening pomagają, ale nie gwarantują poprawnych odpowiedzi.")
