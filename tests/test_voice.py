"""Tests for jarvis.voice module.

All tests use mocks for optional dependencies (pyttsx3, vosk)
and do NOT require microphone, audio hardware, model downloads,
or pyttsx3/vosk actually being installed.
"""

import io
import os
import unittest
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Test 1 – render_speech_to_wav_bytes raises ImportError when pyttsx3 missing
# ---------------------------------------------------------------------------


class TestRenderSpeechToWavBytesMissingDep(unittest.TestCase):
    def setUp(self):
        # Make sure we get a fresh import each time
        self._patcher = patch.dict(
            "sys.modules",
            {"pyttsx3": None, "vosk": None},
        )
        self._patcher.start()
        # Remove cached import if any
        if "jarvis.voice" in sys.modules:
            del sys.modules["jarvis.voice"]

    def tearDown(self):
        self._patcher.stop()
        # Clean up
        sys.modules.pop("jarvis.voice", None)

    def test_import_error_when_pyttsx3_missing(self):
        """When pyttsx3 is not installed, render_speech_to_wav_bytes raises ImportError."""
        from jarvis.voice import render_speech_to_wav_bytes

        with self.assertRaises(ImportError) as ctx:
            render_speech_to_wav_bytes("Bonjour")
        self.assertIn("pyttsx3", str(ctx.exception))


# ---------------------------------------------------------------------------
# Test 2 – render_speech_to_wav_bytes returns bytes when pyttsx3 mocked
# ---------------------------------------------------------------------------


class TestRenderSpeechToWavBytesMocked(unittest.TestCase):
    def setUp(self):
        self._mock_engine = MagicMock()
        self._mock_engine.getProperty.return_value = []

        self._mock_init = MagicMock(return_value=self._mock_engine)

        self._patcher_init = patch("pyttsx3.init", self._mock_init)
        self._patcher_init.start()

        # Create a mock module for pyttsx3
        self._mock_pyttsx3 = MagicMock()
        self._mock_pyttsx3.init = self._mock_init

        sys.modules["pyttsx3"] = self._mock_pyttsx3

        # Remove cached import if any
        if "jarvis.voice" in sys.modules:
            del sys.modules["jarvis.voice"]

    def tearDown(self):
        self._patcher_init.stop()
        sys.modules.pop("pyttsx3", None)
        sys.modules.pop("jarvis.voice", None)

    def test_returns_bytes(self):
        """When pyttsx3 is available (mocked), the function returns bytes."""
        from jarvis.voice import render_speech_to_wav_bytes

        # Configure the mock to write something to the buffer
        self._mock_engine.save_to_file.side_effect = lambda text, buf: buf.write(
            b"RIFF" + b"\x00" * 10  # dummy WAV header
        )

        result = render_speech_to_wav_bytes("Bonjour monde")

        self.assertIsInstance(result, bytes)
        self.assertGreater(len(result), 0)

    def test_calls_run_and_wait(self):
        """The engine.runAndWait should be called."""
        from jarvis.voice import render_speech_to_wav_bytes

        self._mock_engine.save_to_file.side_effect = lambda text, buf: buf.write(b"")

        render_speech_to_wav_bytes("Test")

        self._mock_engine.runAndWait.assert_called_once()


# ---------------------------------------------------------------------------
# Test 3 – French female voice preference
# ---------------------------------------------------------------------------


class TestVoiceSelection(unittest.TestCase):
    def setUp(self):
        self._mock_engine = MagicMock()

        # Create mock voices: French female + French male + English
        self._mock_french_female = MagicMock()
        self._mock_french_female.name = "French Female Voice"
        self._mock_french_female.id = "fr-FR-female"

        self._mock_french_male = MagicMock()
        self._mock_french_male.name = "French Male Voice"
        self._mock_french_male.id = "fr-FR-male"

        self._mock_english = MagicMock()
        self._mock_english.name = "English US"
        self._mock_english.id = "en-US"

        self._mock_engine.getProperty.return_value = [
            self._mock_french_female,
            self._mock_french_male,
            self._mock_english,
        ]

    def test_selects_french_female_voice(self):
        """The module should prefer a French female voice when available."""
        from jarvis.voice import _select_french_female_voice

        _select_french_female_voice(self._mock_engine)

        self._mock_engine.setProperty.assert_called_with(
            "voice", "fr-FR-female"
        )

    def test_falls_back_to_first_voice_when_no_french(self):
        """If no French voice, fall back to the first available voice."""
        self._mock_engine.getProperty.return_value = [
            self._mock_english,
        ]

        from jarvis.voice import _select_french_female_voice

        _select_french_female_voice(self._mock_engine)

        self._mock_engine.setProperty.assert_called_with(
            "voice", "en-US"
        )


# ---------------------------------------------------------------------------
# Test 4 – transcribe_wav_bytes raises ImportError when vosk missing
# ---------------------------------------------------------------------------


class TestTranscribeWavBytesMissingDep(unittest.TestCase):
    def setUp(self):
        self._patcher = patch.dict(
            "sys.modules",
            {"pyttsx3": None, "vosk": None},
        )
        self._patcher.start()
        if "jarvis.voice" in sys.modules:
            del sys.modules["jarvis.voice"]

    def tearDown(self):
        self._patcher.stop()
        sys.modules.pop("jarvis.voice", None)

    def test_import_error_when_vosk_missing(self):
        """When vosk is not installed, transcribe_wav_bytes raises ImportError."""
        from jarvis.voice import transcribe_wav_bytes

        with self.assertRaises(ImportError) as ctx:
            transcribe_wav_bytes(b"dummy")
        self.assertIn("vosk", str(ctx.exception))


# ---------------------------------------------------------------------------
# Test 5 – transcribe_wav_bytes raises RuntimeError when model missing
# ---------------------------------------------------------------------------


class TestTranscribeWavBytesMissingModel(unittest.TestCase):
    def setUp(self):
        # Mock vosk module exists but model is missing on disk
        self._mock_vosk = MagicMock()
        sys.modules["vosk"] = self._mock_vosk
        if "jarvis.voice" in sys.modules:
            del sys.modules["jarvis.voice"]

    def tearDown(self):
        sys.modules.pop("vosk", None)
        sys.modules.pop("jarvis.voice", None)

    def test_runtime_error_when_model_dir_missing(self):
        """When the Vosk model directory does not exist, raises RuntimeError."""
        from jarvis.voice import transcribe_wav_bytes

        with self.assertRaises(RuntimeError) as ctx:
            transcribe_wav_bytes(b"dummy", model_path="/nonexistent/path/xyz")
        self.assertIn("not found", str(ctx.exception).lower())


# ---------------------------------------------------------------------------
# Test 6 – transcribe_wav_bytes returns string when vosk mocked + model exists
# ---------------------------------------------------------------------------


class TestTranscribeWavBytesMocked(unittest.TestCase):
    def setUp(self):
        self._mock_model = MagicMock()
        self._mock_recognizer = MagicMock()
        self._mock_recognizer.AcceptWaveform.return_value = False
        self._mock_recognizer.Result.return_value = '{"text": "bonjour"}'
        self._mock_recognizer.FinalResult.return_value = '{"text": "bonjour"}'

        self._mock_model_cls = MagicMock(return_value=self._mock_model)
        self._mock_recognizer_cls = MagicMock(return_value=self._mock_recognizer)

        self._mock_vosk = MagicMock()
        self._mock_vosk.Model = self._mock_model_cls
        self._mock_vosk.KaldiRecognizer = self._mock_recognizer_cls

        sys.modules["vosk"] = self._mock_vosk

        # Mock wave module
        self._mock_wave = MagicMock()
        self._mock_wave.open.return_value.getframerate.return_value = 16000.0
        self._mock_wave.open.return_value.readframes.return_value = b""
        sys.modules["wave"] = self._mock_wave

        if "jarvis.voice" in sys.modules:
            del sys.modules["jarvis.voice"]

    def tearDown(self):
        sys.modules.pop("vosk", None)
        sys.modules.pop("wave", None)
        sys.modules.pop("jarvis.voice", None)

    @patch("os.path.isdir", return_value=True)
    def test_returns_transcription_string(self, mock_isdir):
        """When vosk and model are available, returns transcribed text."""
        from jarvis.voice import transcribe_wav_bytes

        result = transcribe_wav_bytes(b"dummy_wav")

        self.assertEqual(result, "bonjour")


# ---------------------------------------------------------------------------
# Test 7 – env-var model path override
# ---------------------------------------------------------------------------


class TestEnvVarModelPath(unittest.TestCase):
    def setUp(self):
        self._mock_vosk = MagicMock()
        self._mock_model = MagicMock()
        self._mock_recognizer = MagicMock()
        self._mock_recognizer.AcceptWaveform.return_value = False
        self._mock_recognizer.FinalResult.return_value = '{"text": "ok"}'
        self._mock_vosk.Model = MagicMock(return_value=self._mock_model)
        self._mock_vosk.KaldiRecognizer = MagicMock(
            return_value=self._mock_recognizer
        )
        sys.modules["vosk"] = self._mock_vosk

        self._mock_wave = MagicMock()
        self._mock_wave.open.return_value.getframerate.return_value = 16000.0
        self._mock_wave.open.return_value.readframes.return_value = b""
        sys.modules["wave"] = self._mock_wave

        if "jarvis.voice" in sys.modules:
            del sys.modules["jarvis.voice"]

    def tearDown(self):
        sys.modules.pop("vosk", None)
        sys.modules.pop("wave", None)
        sys.modules.pop("jarvis.voice", None)

    @patch("os.path.isdir", return_value=True)
    def test_uses_env_var_path(self, mock_isdir):
        """JARVIS_VOSK_MODEL_PATH env-var should override the default."""
        import os
        from jarvis.voice import transcribe_wav_bytes

        os.environ["JARVIS_VOSK_MODEL_PATH"] = "/custom/vosk/model"
        try:
            transcribe_wav_bytes(b"dummy")
            # Verify the Model was instantiated with the env-var path
            _, kwargs = self._mock_vosk.Model.call_args
            self.assertIsNone(kwargs)
            call_args = self._mock_vosk.Model.call_args
            self.assertEqual(call_args[0][0], "/custom/vosk/model")
        finally:
            os.environ.pop("JARVIS_VOSK_MODEL_PATH", None)


if __name__ == "__main__":
    unittest.main()
