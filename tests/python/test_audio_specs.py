import pytest
import numpy as np

def test_audio_parameters():
    sample_rate = 16000
    duration_sec = 1.0
    expected_samples = 16000

    assert int(sample_rate * duration_sec) == expected_samples

def test_synthetic_audio_normalization():
    # Test DC offset removal and peak scaling
    audio = np.array([100, 200, 300, 400, 500], dtype=np.float32)
    audio_dc = audio - np.mean(audio)
    assert np.isclose(np.mean(audio_dc), 0.0, atol=1e-5)

    peak = np.max(np.abs(audio_dc))
    audio_norm = (audio_dc / peak) * 0.8
    assert np.isclose(np.max(np.abs(audio_norm)), 0.8, atol=1e-5)
