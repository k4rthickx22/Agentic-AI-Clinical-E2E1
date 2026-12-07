"""
Text-to-speech with a fallback chain. gTTS relies on Google Translate's
unofficial/undocumented endpoint, which periodically returns 403s when
Google changes internal tokens -- a known, recurring issue in the gTTS
project unrelated to anything in this codebase. When that happens, this
falls back to edge-tts (Microsoft Edge's neural voices), which is
independently maintained and unaffected by Google-side changes.

IMPORTANT (Windows): tempfile.NamedTemporaryFile() returns a file object
whose handle is already open. On Windows, a second library (gTTS/edge-tts)
cannot then open that same path to write to it -- the OS enforces an
exclusive lock on the open handle (WinError 32: "process cannot access
the file"). Unix silently allows this, which is why it can go unnoticed
until tested on Windows. The fix: close the handle immediately after
tempfile.mkstemp()/NamedTemporaryFile() creates the path, before any
other library touches that file.
"""
import asyncio
import os
import tempfile

EDGE_VOICES = {
    "en": "en-IN-NeerjaNeural",
    "ta": "ta-IN-PallaviNeural",
    "hi": "hi-IN-SwaraNeural",
}


def _new_temp_path(suffix: str = ".mp3") -> str:
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)  # release the handle immediately -- required on Windows
    return path


def _read_and_delete(path: str) -> bytes:
    with open(path, "rb") as f:
        data = f.read()
    os.unlink(path)
    return data


def _try_gtts(text: str, lang: str) -> bytes:
    from gtts import gTTS

    path = _new_temp_path()
    try:
        gTTS(text=text, lang=lang).save(path)
        return _read_and_delete(path)
    except Exception:
        if os.path.exists(path):
            os.unlink(path)
        raise


def _try_edge_tts(text: str, lang: str) -> bytes:
    import edge_tts

    voice = EDGE_VOICES.get(lang, EDGE_VOICES["en"])
    path = _new_temp_path()
    try:
        async def _run():
            await edge_tts.Communicate(text, voice).save(path)

        asyncio.run(_run())
        return _read_and_delete(path)
    except Exception:
        if os.path.exists(path):
            os.unlink(path)
        raise


def synthesize_speech(text: str, lang: str = "en") -> bytes:
    """
    Returns MP3 bytes. Tries gTTS first, falls back to edge-tts. Raises
    RuntimeError with both underlying error messages if both fail, so
    the real cause is visible rather than a generic message.
    """
    errors = []
    try:
        return _try_gtts(text, lang)
    except Exception as e:  # noqa: BLE001
        errors.append(f"gTTS: {e}")

    try:
        return _try_edge_tts(text, lang)
    except Exception as e:  # noqa: BLE001
        errors.append(f"edge-tts: {e}")

    raise RuntimeError(" | ".join(errors))
