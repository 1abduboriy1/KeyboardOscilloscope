# 〰️ KeyboardOscilloscope

A Python-based polyphonic synthesizer and real-time oscilloscope. Press your computer keyboard keys to play musical tones, and watch as multiple frequencies combine into complex, visible waveforms.

## ✨ Features
* **Real-time Audio Visualization:** Uses Pygame to render live waveform data as an oscilloscope trace.
* **Polyphonic Synthesis:** Powered by `sounddevice` and `numpy`, generating continuous sine waves on a low-latency audio thread.
* **Responsive Audio Engine:** Phase-continuous waveform generation prevents popping or clicking when combining multiple keys (chords).

## 🚀 How to Run

1. Clone or download this repository.
2. Ensure you have Python 3.7+ installed.
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt