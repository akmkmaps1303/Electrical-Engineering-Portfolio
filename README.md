Electrical Engineering Portfolio
I build ESP32 systems that measure sound and vibration. Both projects use a fast Fourier transform (FFT) to find the strongest frequency in a signal. The audio analyzer displays that frequency on the device. The vibration monitor tests how well it predicts a fan’s operating setting.
01 · Real-Time Audio Spectrum Analyzer
I connected an INMP441 microphone and an OLED display to an ESP32. The ESP32 samples audio, computes the frequency spectrum and displays the dominant frequency in real time.
I tested the analyzer with known tones. It identified 500 Hz and 1,000 Hz correctly and reported 437 Hz for a 440 Hz tone. A 110 Hz tone produced a 312 Hz reading, which makes low-frequency detection a priority for further testing.
02 · Fan Vibration Monitoring and Classification
I mounted an ADXL345 accelerometer on a desk fan and used Python to classify four settings from three-axis vibration measurements. I used 12 recordings to develop the models, then tested them on 12 new recordings from the same setup.
Model inputs	Correct predictions on new recordings
Per-axis RMS acceleration and peak frequency	11/12 (91.7%)
Combined RMS acceleration	10/12 (83.3%)
Peak frequency alone	9/12 (75.0%)
The HIGH setting’s mean peak shifted from 30.14 Hz to 35.06 Hz. All three new HIGH peaks fell within the original LOW range. Peak frequency alone missed all three HIGH trials, while adding the vibration strength on each axis recovered two of them.
![Mean and range of dominant frequencies for each fan setting in the original and validation recordings](./GitHub%20Upload/Project_2_Vibration/Images/peak_comparison.png)
View the wiring diagram · Explore all 24 trials
