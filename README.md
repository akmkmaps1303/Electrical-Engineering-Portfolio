# Electrical Engineering Portfolio

### Akshay Kolvapally
**University of Pittsburgh | Engineering**

Welcome to my electrical engineering portfolio. My projects explore embedded systems, digital signal processing, sensor integration, machine learning, and control systems through hands-on experimentation and hardware development.

---

## Engineering Projects

| Project | Engineering Field | Status |
|---|---|---|
| [01 — Real-Time Audio Spectrum Analyzer](./GitHub%20Upload/Project_1_Audio_Spectrum_Analyzer/) | Digital Signal Processing | ✅ Completed |
| [02 — Vibration Monitoring and Classification](./GitHub%20Upload/Project_2_Vibration/) | Embedded Systems & Machine Learning | ✅ Completed |
| 03 — Servo Control System | Control Systems & Robotics | Planned |

---

## Project 01 — Real-Time Audio Spectrum Analyzer

Developed an ESP32-based audio spectrum analyzer capable of capturing audio signals, performing Fast Fourier Transform (FFT) calculations, and displaying dominant frequencies in real time.

### Technical Highlights

- Real-time digital signal processing
- I2S microphone integration
- FFT-based frequency detection
- OLED display integration
- Experimental frequency response testing

### Hardware and Software

`ESP32` `INMP441` `OLED` `C++` `Arduino IDE` `FFT`

[View Complete Project →](./GitHub%20Upload/Project_1_Audio_Spectrum_Analyzer/)

---

## Project 02 — Vibration Monitoring and Classification

Developed a MEMS-based vibration monitoring system using an ESP32 and ADXL345 accelerometer to identify mechanical operating conditions through statistical analysis and machine learning.

### Technical Highlights

- Three-axis acceleration acquisition
- Python-based automated data collection
- Root Mean Square (RMS) analysis
- Frequency-domain analysis using FFT
- Nearest-centroid classification
- Cross-validation and independent experimental testing

### Experimental Results

| Classification Method | Validation Accuracy |
|---|---:|
| Combined RMS | 83.3% |
| Three-Axis RMS + FFT | **91.7%** |
| Dominant Frequency | 75.0% |

**24 experimental trials conducted, including 12 independent validation trials.**

### Frequency Analysis

![Frequency Comparison](./GitHub%20Upload/Project_2_Vibration/Images/peak_comparison.png)

### Hardware and Software

`ESP32` `ADXL345` `Python` `C++` `NumPy` `Pandas` `Matplotlib`

[View Complete Project →](./GitHub%20Upload/Project_2_Vibration/)

---

## Technical Skills

| Category | Technologies |
|---|---|
| Programming | Python, C++, Java |
| Embedded Systems | ESP32, Arduino |
| Communication Protocols | I2C, I2S, UART |
| Signal Processing | FFT, RMS, Frequency Analysis |
| Machine Learning | Classification, Feature Selection, Cross-Validation |
| Data Analysis | NumPy, Pandas, Matplotlib, Excel |
| Development Tools | VS Code, Arduino IDE, GitHub |

---

## Engineering Interests

- Embedded Systems
- Digital Signal Processing
- Robotics and Control Systems
- Aerospace Electronics
- Artificial Intelligence and Machine Learning
- Electrical Power Systems
