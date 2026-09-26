import pytest
import numpy as np
import librosa
from scipy.signal import get_window

def test_mel_filterbank_dimensions():
    sr = 16000
    n_fft = 512
    n_mels = 128
    
    mel_filters = librosa.filters.mel(
        sr=sr,
        n_fft=n_fft,
        n_mels=n_mels,
        fmin=0.0,
        fmax=8000.0,
        htk=False,
        norm="slaney"
    )
    # Shape should be (128, 257)
    assert mel_filters.shape == (128, 257)

def test_hann_window_dimensions():
    n_fft = 512
    hann = get_window("hann", n_fft, fftbins=True)
    assert len(hann) == 512

def test_dct_matrix_dimensions():
    n_mels = 128
    n_mfcc = 20
    dct = np.zeros((n_mfcc, n_mels), dtype=np.float32)
    for k in range(n_mfcc):
        for n in range(n_mels):
            scale = np.sqrt(1.0 / n_mels) if k == 0 else np.sqrt(2.0 / n_mels)
            dct[k, n] = scale * np.cos(np.pi * k * (2.0 * n + 1.0) / (2.0 * n_mels))
    
    assert dct.shape == (20, 128)
