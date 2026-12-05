"""Offline voice module for J.A.R.V.I.S. (v0.2 prototype).

Provides:
  - Local text-to-speech via pyttsx3 (French female voice preferred).
  - Offline speech-to-text via Vosk (French model).

Both are OPTIONAL dependencies and are gracefully handled when absent.
"""

import io
import os
from typing import Optional

# ---------------------------------------------------------------------------
# Text-to-Speech (pyttsx3)
# ---------------------------------------------------------------------------

def _get_engine() -> object:
    """Return a pyttsx3 engine instance, raising ImportError if not installed."""
    try:
        import pyttsx3
    except ImportError:
        raise ImportError(
            "pyttsx3 is not installed. Install it for voice features: "
            "`pip install pyttsx3`"
        )
    return pyttsx3.init()


def _select_french_female_voice(engine: object) -> None:
    """Select a French female voice if available; otherwise keep the default."""
    voices = engine.getProperty("voices")
    for voice in voices:
        # Prefer voices whose metadata indicates French + female
        if "fr" in voice.name.lower() or "french" in voice.name.lower():
            if "female" in voice.name.lower() or "femme" in voice.name.lower():
                engine.setProperty("voice", voice.id)
                return
            # If no explicit gender but French, take the first French match
            engine.setProperty("voice", voice.id)
            return
    # Fallback: use the first installed voice (index 0)
    if voices:
        engine.setProperty("voice", voices[0].id)


def render_speech_to_wav_bytes(
    text: str,
    rate: int = 180,
    volume: float = 1.0,
) -> bytes:
    """Render *text* to speech and return a WAV bytes buffer.

    * No audio is played — the result is purely in-memory.
    * French female voices are preferred when available.
    * Raises ``ImportError`` when pyttsx3 is not installed.

    Parameters
    ----------
    text : str
        The text to synthesise.
    rate : int
        Speaking rate in words per minute.
    volume : float
        Volume 0.0 – 1.0.

    Returns
    -------
    bytes
        A WAV-encoded byte buffer.
    """
    engine = _get_engine()
    _select_french_female_voice(engine)
    engine.setProperty("rate", rate)
    engine.setProperty("volume", volume)

    buffer = io.BytesIO()
    engine.save_to_file(text, buffer)
    engine.runAndWait()
    wav_bytes = buffer.getvalue()
    buffer.close()
    return wav_bytes


# ---------------------------------------------------------------------------
# Speech-to-Text (Vosk)
# ---------------------------------------------------------------------------

def transcribe_wav_bytes(
    wav_bytes: bytes,
    model_path: Optional[str] = None,
    sample_rate: float = 16000.0,
) -> str:
    """Transcribe a WAV bytes buffer using an offline Vosk model.

    * Requires the ``vosk`` package and a valid Vosk model directory.
    * Falls back to ``JARVIS_VOSK_MODEL_PATH`` env-var, then
      ``models/vosk-model-fr`` relative to the project root.
    * Raises clear ``RuntimeError`` / ``ImportError`` when optional
      dependencies or the model are missing.

    Parameters
    ----------
    wav_bytes : bytes
        Raw WAV data to transcribe.
    model_path : str, optional
        Path to the Vosk model.  If ``None``, the env-var / default is used.
    sample_rate : float
        Expected sample rate of the audio.

    Returns
    -------
    str
        The transcribed text (French).
    """
    try:
        from vosk import Model, KaldiRecognizer
        import wave
    except ImportError:
        raise ImportError(
            "vosk is not installed. Install it for speech-to-text: "
            "`pip install vosk`  (see https://alphacephei.com/vosk/install)"
        )

    if model_path is None:
        model_path = os.environ.get(
            "JARVIS_VOSK_MODEL_PATH",
            os.path.join("models", "vosk-model-fr"),
        )

    if not os.path.isdir(model_path):
        raise RuntimeError(
            f"Vosk model directory not found at '{model_path}'. "
            f"Download a French model from https://alphacephei.com/vosk/models "
            f"and place it in the expected location (set "
            f"JARVIS_VOSK_MODEL_PATH to override)."
        )

    model = Model(model_path)
    wf = wave.open(io.BytesIO(wav_bytes), "rb")
    recognizer = KaldiRecognizer(model, wf.getframerate() or sample_rate)

    data = wf.readframes(4096)
    while data:
        if not recognizer.AcceptWaveform(data):
            pass
        else:
            result = recognizer.Result()
            wf.close()
            import json
            return json.loads(result).get("text", "")
        data = wf.readframes(4096)

    wf.close()
    final = recognizer.FinalResult()
    import json
    return json.loads(final).get("text", "")
