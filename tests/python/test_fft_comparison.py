import pytest
import numpy as np
from scipy.signal import get_window

def test_numpy_512_fft_numerical_consistency():
    # Verify 512-point real FFT output structure
    fft_size = 512
    t = np.linspace(0, 1.0, fft_size, endpoint=False)
    signal = np.sin(2 * np.pi * 10 * t).astype(np.float32)
    
    window = get_window("hann", fft_size, fftbins=True).astype(np.float32)
    windowed = signal * window
    
    fft_res = np.fft.rfft(windowed, n=fft_size)
    assert len(fft_res) == (fft_size // 2 + 1)  # 257 positive frequency bins
    assert np.abs(fft_res[0].imag) < 1e-5  # DC bin imaginary part is near zero
