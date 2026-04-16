import torch
import soundfile as sf
import numpy as np

try:
    import resampy
    RESAMPY_AVAILABLE = True
except ImportError:
    RESAMPY_AVAILABLE = False

from transformers import pipeline

TARGET_SR = 16000
MODEL_ID = "openai/whisper-large-v3-turbo"


def load_asr_pipeline():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if torch.cuda.is_available() else torch.float32

    asr = pipeline(
        "automatic-speech-recognition",
        model=MODEL_ID,
        dtype=dtype,
        device=device,
        generate_kwargs={"language": "english"},
    )
    return asr


def transcribe(asr_pipeline, audio_path: str) -> str:
    """
    Transcribe an audio file to text.

    Args:
        asr_pipeline: Loaded HuggingFace ASR pipeline
        audio_path: Path to .wav audio file

    Returns:
        Transcribed text string
    """
    audio, sample_rate = sf.read(audio_path)

    # Stereo → mono
    if audio.ndim > 1:
        audio = audio.mean(axis=1)

    audio = audio.astype(np.float32)

    # Resample if needed
    if sample_rate != TARGET_SR:
        if RESAMPY_AVAILABLE:
            audio = resampy.resample(audio, sample_rate, TARGET_SR)
            sample_rate = TARGET_SR
        else:
            raise RuntimeError(
                f"Audio sample rate is {sample_rate}Hz but {TARGET_SR}Hz is required. "
                "Install resampy: pip install resampy"
            )

    result = asr_pipeline(
        {"array": audio, "sampling_rate": sample_rate},
        return_timestamps=True,
        ignore_warning=True,
    )

    return result["text"].strip()
