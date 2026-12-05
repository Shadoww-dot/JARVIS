'''Local Streamlit interface for J.A.R.V.I.S.'''
import io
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

    st.divider()
    st.subheader("Voix (v0.2)")
    enable_voice = st.checkbox(
        "Activer les fonctionnalités vocales",
        value=settings.enable_voice,
        key="enable_voice_checkbox",
    )
    # Store opt-in state
    if "enable_voice" not in st.session_state:
        st.session_state.enable_voice = enable_voice
    else:
        st.session_state.enable_voice = enable_voice

# Voice controls (only visible when opted-in)
latest_assistant_reply = None

if st.session_state.enable_voice and "messages" in st.session_state and st.session_state.messages:
    for msg in reversed(st.session_state.messages):
        if msg["role"] == "assistant":
            latest_assistant_reply = msg["content"]
            break

if st.session_state.enable_voice and latest_assistant_reply:
    if st.button("Lire la réponse ◈"):
        from jarvis.voice import render_speech_to_wav_bytes
        try:
            wav_bytes = render_speech_to_wav_bytes(latest_assistant_reply)
            audio_buffer = io.BytesIO(wav_bytes)
            audio_buffer.name = "response.wav"
            st.audio(audio_buffer, format="audio/wav")
        except ImportError as exc:
            st.error(f"Synthèse vocale indisponible : {exc}")
        except Exception as exc:
            st.error(f"Erreur de synthèse vocale : {exc}")

# One-shot microphone input (only when voice enabled)
if st.session_state.enable_voice:
    with st.form("voice_input_form", clear_on_submit=True):
        from streamlit.components.v1 import components as st_components

        # Check if Streamlit has audio_input
        try:
            from streamlit import experimental_audio_input as audio_input_func
            has_audio_input = True
        except (ImportError, AttributeError):
            has_audio_input = False

        if has_audio_input:
            wav_bytes = audio_input_func("Parlez…")
            if wav_bytes:
                # Transcribe with Vosk
                from jarvis.voice import transcribe_wav_bytes
                try:
                    transcription = transcribe_wav_bytes(
                        wav_bytes,
                        model_path=settings.vosk_model_path,
                    )
                    prompt = transcription.strip()
                except (ImportError, RuntimeError) as exc:
                    st.warning(f"Transcription locale non disponible : {exc}")
                    prompt = st.text_input(
                        "Texte saisi manuellement (transcription indisponible)",
                        key="voice_text_fallback",
                    )
                    st.form_submit_button("Envoyer")
                    if prompt:
                        st.session_state.messages.append(
                            {"role": "user", "content": prompt}
                        )
                        with st.chat_message("user"):
                            st.markdown(prompt)
                        answer = assistant.respond(prompt)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": answer}
                        )
                        with st.chat_message("assistant"):
                            st.markdown(answer)
                else:
                    if prompt:
                        st.session_state.messages.append(
                            {"role": "user", "content": prompt}
                        )
                        with st.chat_message("user"):
                            st.markdown(prompt)
                        answer = assistant.respond(prompt)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": answer}
                        )
                        with st.chat_message("assistant"):
                            st.markdown(answer)
        else:
            st.warning(
                "Votre version de Streamlit ne supporte pas encore "
                "`st.audio_input`. Merci de passer à Streamlit >= 1.40. "
                "Vous pouvez saisir le texte ci-dessous à la place."
            )
            prompt = st.text_input("Saisie manuelle (micro indisponible)")
            st.form_submit_button("Envoyer")
            if prompt:
                st.session_state.messages.append(
                    {"role": "user", "content": prompt}
                )
                with st.chat_message("user"):
                    st.markdown(prompt)
                answer = assistant.respond(prompt)
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )
                with st.chat_message("assistant"):
                    st.markdown(answer)
        st.stop()  # avoid duplicate text_input below when voice is active

# Standard chat input
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Écrivez à JARVIS…")
if prompt and not st.session_state.enable_voice:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    answer = assistant.respond(prompt)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)

st.divider()
st.caption("Prototype v0.2 · Commandes vocales et synthèse locale · Prototype local")
