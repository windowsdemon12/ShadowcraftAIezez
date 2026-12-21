import subprocess
import sys
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="ShadowcraftAI", page_icon="🧠", layout="centered")
st.title("🧠 ShadowcraftAI")
st.caption("Wersja 0.7 — odpowiedzi oparte na bazie wiedzy, bez losowego bełkotu.")

checkpoint = Path("checkpoints/shadowcraftai.pt")
left, right = st.columns(2)
with left:
    st.metric("Silnik rozmowy", "Knowledge RAG")
with right:
    st.metric("Transformer", "Wytrenowany" if checkpoint.exists() else "Eksperymentalny")

st.subheader("Porozmawiaj z ShadowcraftAI")
st.write("Wpisz pytanie. Asystent wyszuka najlepiej pasującą odpowiedź w swojej bazie wiedzy.")
prompt = st.text_input("Twoja wiadomość", value="Cześć! Kim jesteś?")
if st.button("Wyślij", type="primary", use_container_width=True):
    if not prompt.strip():
        st.warning("Najpierw wpisz pytanie.")
    else:
        try:
            with st.spinner("Analizuję pytanie i przeszukuję bazę wiedzy..."):
                result = subprocess.run(
                    [sys.executable, "-m", "shadowcraftai.generate", "--prompt", prompt],
                    capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                st.markdown("**ShadowcraftAI:**")
                st.write(result.stdout.strip())
            else:
                st.error("Wystąpił błąd.")
                st.code((result.stdout + "\n" + result.stderr)[-6000:])
        except subprocess.TimeoutExpired:
            st.error("Odpowiedź przekroczyła limit czasu.")

st.divider()
st.subheader("Trening własnego Transformera")
st.caption("To osobny eksperyment badawczy. Trening nie zmienia jeszcze odpowiedzi z bazy wiedzy — nie będziemy udawać, że mały model znakowy potrafi już prowadzić rozmowę.")
if st.button("▶️ Uruchom trening Transformera", use_container_width=True):
    try:
        with st.spinner("Trwa trening eksperymentalnego modelu..."):
            result = subprocess.run([sys.executable, "-m", "shadowcraftai.train"],
                                    capture_output=True, text=True, timeout=1800)
        if result.returncode == 0:
            st.success("Trening zakończony. Zapisano checkpoint.")
        else:
            st.error("Trening nie powiódł się.")
        st.code((result.stdout + "\n" + result.stderr)[-10000:] or "Brak komunikatu.")
    except subprocess.TimeoutExpired:
        st.error("Trening przekroczył limit czasu hostingu.")

st.caption("Baza wiedzy jest ograniczona. Gdy nie ma pewnej odpowiedzi, ShadowcraftAI powinno to jasno powiedzieć.")
