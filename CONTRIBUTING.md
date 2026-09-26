# Contributing to HEY ISRO

Thank you for your interest in contributing to **HEY ISRO – Ultra-Low-Power TinyML Voice Activation**!

## How to Contribute

1. **Fork the Repository**: Create your own branch from `main`.
2. **Setup Development Environment**:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r training/requirements.txt
   ```
3. **Run Unit Tests**:
   Ensure all Python unit tests pass before submitting a Pull Request:
   ```powershell
   pytest tests/python -v
   ```
4. **Firmware & Math Alignment**:
   If modifying DSP or feature extraction algorithms in `firmware/` or `training/`, verify numerical consistency using:
   ```powershell
   python tools/validation/compare_fft_512.py
   python tools/validation/compare_mfcc.py
   ```
5. **Submit a Pull Request**:
   Describe your changes clearly, link related issues, and adhere to the project's code quality guidelines.

## Code Style
- **Python**: PEP 8 compliance, explicit type hints where beneficial, descriptive docstrings.
- **C/C++**: Standard Arduino/ESP-IDF conventions, explicit static buffer allocation, no dynamic heap allocations in inner loop.
