'''Local Streamlit interface for J.A.R.V.I.S.'''
import streamlit as st
from config.settings import settings
from jarvis.assistant import JarvisAssistant
from jarvis.memory import MemoryStore

st.set_page_config(page_title="J.A.R.V.I.S.", page_icon="◈", layout="wide")

@st.cache_resource
def get_assistant():
    return JarvisAssistant(MemoryStore(settings.database_path))

assistant = get_assistant()

st.title("J.A.R.V.I.S.")
st.caption("Assistant personnel intelligent · Prototype local")

with st.sidebar:
    st.subheader("Système")
    st.success("Interface opérationnelle")
    st.write("Langue : Français")
    st.write("Mémoire : SQLite locale")
    st.write(f"Actions système : {'Activées' if settings.enable_system_actions else 'Désactivées'}")
    st.divider()
    st.subheader("Mémoire")
    memories = assistant.memory.recent(20)
    if memories:
        for memory_id, content, created_at in memories:
            with st.expander(f"#{memory_id} · {created_at}"):
                st.write(content)
                if st.button("Oublier", key=f"forget_{memory_id}"):
                    assistant.memory.forget(memory_id)
                    st.rerun()
    else:
        st.caption("Aucun souvenir enregistré.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Écrivez à JARVIS…")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    answer = assistant.respond(prompt)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)

st.divider()
st.caption("Prototype v0.1 · Les commandes PC, la voix et l'accès iPhone ne sont pas encore activés.")
