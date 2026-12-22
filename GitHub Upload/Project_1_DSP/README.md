# ESP32 Real-Time Audio Spectrum Analyzer

**Embedded Systems | Digital Signal Processing | C++ | I²S | FFT**

## Overview

This project is a working real-time audio spectrum analyzer built with an ESP32, an INMP441 digital microphone, and a 128×64 SSD1306 OLED display. The microphone captures audio, the ESP32 computes a Fast Fourier Transform (FFT), and the OLED displays a dominant-frequency estimate and 16 animated frequency bands.

The project explores digital audio sampling, frequency-domain analysis, embedded programming, hardware integration, debugging, and experimental validation.

## Demonstration

![Completed hardware prototype](Documentation/prototype.jpg)

![OLED displaying the frequency spectrum](Documentation/oled_display_1000hz.jpg)

![Frequency-test setup](Documentation/1000hz_tone_near_microphone.jpg)

> **Note:** Image links assume these exact filenames. If your photos have different names or extensions, update the paths above.

## Hardware and software

| Hardware | Purpose |
|---|---|
| ESP32-WROOM-32 development board | Audio processing and display control |
| INMP441 I²S microphone | Digital audio acquisition |
| SSD1306 128×64 I²C OLED | Live spectrum visualization |
| Breadboard and jumper wires | Electrical connections |

**Software:** Arduino IDE, C++, ESP32 Arduino core, `ESP_I2S`, `arduinoFFT` (2.x), `Wire`, `Adafruit_GFX`, and `Adafruit_SSD1306`.

## Wiring

![Wiring diagram](Documentation/wiring_diagram.png)

| ESP32 pin | Module pin |
|---|---|
| GPIO21 | OLED SDA |
| GPIO22 | OLED SCL |
| GPIO26 | INMP441 SCK |
| GPIO25 | INMP441 WS |
| GPIO33 | INMP441 SD |
| 3V3 | OLED VCC and INMP441 VDD |
| GND | OLED GND, INMP441 GND, and INMP441 L/R |

The OLED and microphone share the ESP32's 3.3 V supply and common ground. Connecting INMP441 L/R to ground selects the left I²S channel.

## Signal-processing pipeline

**Sound → INMP441 (I²S) → ESP32 sample buffer → DC-offset removal → Hamming window → FFT → 16 frequency bands → OLED**

| Parameter | Value |
|---|---:|
| Audio sampling rate | 16,000 samples/s per channel |
| FFT size | 512 samples |
| Frequency-bin spacing | 31.25 Hz (`16000 / 512`) |
| Audio block duration | 32 ms (`512 / 16000`) |
| Display | 16 frequency bands on a 128×64 OLED |

The displayed bars represent **relative FFT magnitudes**, not calibrated sound-pressure levels in decibels. Bar smoothing reduces flicker.

## Experimental results

A tone generator supplied known frequencies for comparison with the OLED's displayed dominant-frequency estimate.

| Input frequency | Approximate displayed value | Observation |
|---|---:|---|
| 110 Hz | 312 Hz | Incorrect identification in the tested configuration |
| 220 Hz | 218 Hz | Close to the nearest FFT bin (218.75 Hz) |
| 440 Hz | 437 Hz | Close to the nearest FFT bin (437.5 Hz) |
| 500 Hz | 500 Hz | Matched displayed input |
| 1,000 Hz | 1,000 Hz | Matched displayed input |
| 2,000 Hz | 2,000 Hz | Matched displayed input |
| 4,000 Hz | 4,000 Hz | Matched displayed input |

The values above are the **reported OLED readings**; the display truncates fractional frequency values in this version. Frequencies exactly on FFT bins are particularly easy to identify. The unsuccessful 110 Hz test is retained to document a limitation of the tested implementation: its strongest-bin search originally excluded frequencies below 218.75 Hz (bin 7).

Detailed tables and calculations: [Frequency tests workbook](Data/frequency_tests.xlsx).

### Noise-gating experiment

Approximate peak FFT magnitudes observed during testing:

| Condition | Peak magnitude |
|---|---:|
| Quiet room | 312 |
| Normal speech | 50,000 |
| 1,000 Hz tone | 94,000 |

A provisional magnitude threshold of **2,000** was added so the bars settle in a quiet room while still reacting to speech and test tones. This is an environment-specific **noise gate**, not an absolute acoustic calibration.

## Source code

The main working program is in [`Arduino_Code/Audio_Spectrum_Analyzer/`](Arduino_Code/Audio_Spectrum_Analyzer/). Earlier test programs document OLED bring-up, microphone acquisition, simulated FFT validation, and real-microphone frequency testing.

To reproduce the build, use an ESP32-compatible Arduino IDE setup with the libraries named above, follow the wiring table, and upload the main `.ino` sketch to the ESP32. The OLED's I²C address is `0x3C` in this configuration.

## Limitations and next steps

- Improve low-frequency detection; retest 110 Hz after revising the FFT peak-search range.
- Explore larger FFT blocks for finer bin spacing, accounting for increased latency and memory use.
- Measure update rate and accuracy for tones between FFT bins.
- Explore adaptive or per-band noise-floor estimation.

## Key engineering skills

Embedded C++, ESP32 development, I²S acquisition, I²C display control, FFT-based DSP, breadboard prototyping, experimental measurement, and iterative debugging.
