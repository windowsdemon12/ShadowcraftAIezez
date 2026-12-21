import subprocess
import sys
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="ShadowcraftAI", page_icon="🧠", layout="centered")

st.title("🧠 ShadowcraftAI")
st.caption("Twój pierwszy panel do trenowania eksperymentalnego modelu.")

checkpoint = Path("checkpoints/shadowcraftai.pt")

left, right = st.columns(2)
with left:
    st.metric("Model", "Transformer 0.3.0")
with right:
    st.metric("Checkpoint", "Gotowy" if checkpoint.exists() else "Brak")

st.subheader("1. Trening")
st.write("Uruchom mały trening demonstracyjny na dostępnym darmowym CPU.")
if st.button("▶️ Uruchom trening", type="primary", use_container_width=True):
    with st.spinner("Trening trwa… nie zamykaj tej strony."):
        result = subprocess.run(
            [sys.executable, "-m", "shadowcraftai.train"],
            capture_output=True,
            text=True,
            timeout=1800,
        )
    if result.returncode == 0:
        st.success("Trening zakończony. Model zapisano.")
    else:
        st.error("Trening nie powiódł się. Szczegóły poniżej.")
    st.code((result.stdout + "\n" + result.stderr)[-12000:] or "Brak komunikatu.")

st.divider()
st.subheader("2. Wypróbuj model")
prompt = st.text_input("Początek tekstu", value="Cześć")
tokens = st.slider("Długość odpowiedzi", 20, 200, 80)
if st.button("Generuj tekst", use_container_width=True):
    if not checkpoint.exists():
        st.warning("Najpierw uruchom trening.")
    else:
        with st.spinner("Model generuje tekst…"):
            result = subprocess.run(
                [sys.executable, "-m", "shadowcraftai.generate",
                 "--prompt", prompt, "--tokens", str(tokens)],
                capture_output=True,
                text=True,
                timeout=120,
            )
        if result.returncode == 0:
            st.text_area("Wynik ShadowcraftAI", result.stdout, height=180)
        else:
            st.error("Nie udało się wygenerować tekstu.")
            st.code((result.stdout + "\n" + result.stderr)[-8000:])

st.caption("Uwaga: to mały model edukacyjny, a nie jeszcze pełnoprawny asystent AI. Darmowy hosting ma limity CPU, pamięci i czasu działania.")
