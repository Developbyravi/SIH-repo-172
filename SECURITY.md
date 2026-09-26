# Security Policy — HEY ISRO

## Security Philosophy & Principles
The **HEY ISRO** project is designed with an edge-first, privacy-aware security architecture:
1. **Local Wake-Word Processing**: Raw ambient audio is captured and processed strictly on the ESP32-S3 edge device.
2. **Post-Trigger Streaming Only**: Audio streaming over Wi-Fi is initiated **only** after the local INT8 DS-CNN model confirms the "HEY ISRO" wake-word activation with confidence smoothing.
3. **No Secret Storage in Code**: Wi-Fi passwords, server endpoints, and API credentials are kept out of source code repositories.

## Handling Credentials and Secrets
- Never commit `.env`, Wi-Fi passwords, private keys, or API tokens to this repository.
- Use `firmware/config/config.h.example` or `.env.example` as reference templates for your local setup.
- If credentials are accidentally committed, revoke them immediately and purge git history.

## Dataset & Privacy
- Private audio recordings containing personal voice data are excluded from version control (`.gitignore`).
- Only synthetic, sample, or explicitly authorized recordings are published.

## Reporting Vulnerabilities
If you discover a security vulnerability, credential exposure, or privacy flaw:
1. **Do NOT open a public GitHub Issue.**
2. Send a detailed report to the project maintainers via Smart India Hackathon 2026 team communications.
3. Maintainers will acknowledge within 48 hours and work on a fix.
