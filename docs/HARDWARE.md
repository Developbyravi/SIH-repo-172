# HEY ISRO — Hardware Specifications & Wiring Guide

## Hardware Specifications

### Target Microcontroller: ESP32-S3 WROOM-1 N16R8
- **CPU**: Dual-core 32-bit Xtensa LX7 @ 240 MHz
- **Vector Extensions**: Vector instructions for AI / DSP acceleration
- **SRAM**: 512 KB Internal SRAM
- **PSRAM**: 8 MB Octal PSRAM (OPI)
- **Flash**: 16 MB Quad SPI Flash
- **Wireless**: 2.4 GHz Wi-Fi (802.11 b/g/n) + Bluetooth 5 (LE)
- **USB**: Native USB OTG / Serial

### Microphone: INMP441 I2S Digital Omnidirectional Microphone
- **Interface**: I2S Digital Interface
- **Sample Rate**: Up to 48 kHz (Configured at 16 kHz)
- **Resolution**: 24-bit (Configured/Truncated to 16-bit PCM)
- **SNR**: 61 dBA

### Audio Amplifier & Speaker (Optional / Post-Trigger Response)
- **Amplifier**: SmartElex MAX98357A I2S Class D Amplifier
- **Speaker**: 4 Ω 3 W Speaker

---

## Wiring & Pinout Table

```
  INMP441 Microphone               ESP32-S3 Dev Board
  +------------------+             +------------------+
  | VDD              |------------>| 3.3V             |
  | GND              |------------>| GND              |
  | SCK (BCLK)       |------------>| GPIO 5           |
  | WS (LRC)         |------------>| GPIO 6           |
  | SD (DIN)         |------------>| GPIO 4           |
  | L/R              |------------>| GND (Left Ch)    |
  +------------------+             +------------------+
```

| Component | Pin | ESP32-S3 GPIO | Purpose / Notes |
| :--- | :--- | :--- | :--- |
| **INMP441** | VDD | 3.3V | Power Supply (3.3V DC) |
| **INMP441** | GND | GND | Ground |
| **INMP441** | SCK / BCLK | GPIO 5 | I2S Bit Clock |
| **INMP441** | WS / LRC | GPIO 6 | I2S Word Select (Frame Clock) |
| **INMP441** | SD / DIN | GPIO 4 | I2S Data Input |
| **INMP441** | L/R | GND | **Configured for LEFT I2S Channel** |
| **MAX98357A** | LRC | GPIO 17 | I2S Word Select Output (Optional) |
| **MAX98357A** | BCLK | GPIO 16 | I2S Bit Clock Output (Optional) |
| **MAX98357A** | DIN | GPIO 15 | I2S Data Output (Optional) |
| **LED** | Anode | GPIO 2 | Status LED Indicator |

---

## Power Considerations

- **Operating Voltage**: 3.3V DC for INMP441 microphone and ESP32-S3 core.
- **Power Supply**: USB-C 5V input to onboard regulator.
- **Idle Power Consumption**: Low-power listening state operates with Wi-Fi radio powered off until wake-word activation occurs.
