import secrets
import streamlit as st

from shadowcraftai.knowledge import answer_question
from shadowcraftai.storage import add_message, add_knowledge, get_history, init_db

st.set_page_config(page_title="ShadowcraftAI", page_icon="🧠", layout="centered")
st.title("🧠 ShadowcraftAI")
st.caption("Wersja 0.8 — wspólny silnik wiedzy, pamięć sesji i API dla urządzeń.")

init_db()
if "session_id" not in st.session_state:
    st.session_state.session_id = "web-" + secrets.token_urlsafe(12)
if "chat" not in st.session_state:
    st.session_state.chat = get_history(st.session_state.session_id, limit=30)

st.subheader("Rozmowa")
for item in st.session_state.chat:
    with st.chat_message("user" if item["role"] == "user" else "assistant"):
        st.write(item["content"])

prompt = st.chat_input("Napisz do ShadowcraftAI...")
if prompt:
    history = st.session_state.chat[-8:]
    search_prompt = prompt
    if len(prompt.split()) <= 5:
        previous = next((m["content"] for m in reversed(history) if m["role"] == "user"), "")
        if previous and prompt.lower() not in {"tak", "nie", "hej", "cześć", "dzięki"}:
            search_prompt = previous + " " + prompt

    answer, confidence, source = answer_question(search_prompt)
    add_message(st.session_state.session_id, "user", prompt)
    add_message(st.session_state.session_id, "assistant", answer)
    st.session_state.chat = get_history(st.session_state.session_id, limit=30)
    st.rerun()

with st.expander("Dodaj wiedzę do ShadowcraftAI"):
    st.caption("Dodany przykład będzie dostępny dla panelu i API. Wpisuj sprawdzone informacje.")
    with st.form("knowledge_form", clear_on_submit=True):
        question = st.text_input("Pytanie / temat")
        answer = st.text_area("Poprawna odpowiedź")
        submitted = st.form_submit_button("Dodaj do bazy")
        if submitted:
            try:
                add_knowledge(question, answer)
                st.success("Dodano! Nowa wiedza jest już dostępna.")
            except ValueError as exc:
                st.error(str(exc))

with st.expander("Pamięć rozmowy"):
    st.write("Historia jest przechowywana osobno dla tej sesji. Możesz ją wyczyścić.")
    if st.button("Wyczyść historię tej sesji"):
        from shadowcraftai.storage import clear_history
        clear_history(st.session_state.session_id)
        st.session_state.chat = []
        st.rerun()

st.divider()
st.subheader("Silnik eksperymentalny")
st.info("Transformer trenowany od zera nadal jest eksperymentem. Nie steruje jeszcze odpowiedziami w rozmowie.")
st.caption("API: endpointy /health, /chat, /history/{session_id} i /knowledge. Szczegóły integracji są w README.")
