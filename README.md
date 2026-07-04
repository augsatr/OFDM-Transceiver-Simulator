# OFDM Transceiver Simulator

A complete Orthogonal Frequency Division Multiplexing (OFDM) transceiver simulation in Python with an interactive Streamlit dashboard.

## Overview

This project implements a full OFDM communication chain — from bit generation to QAM modulation, OFDM modulation/demodulation, channel modeling (AWGN, multipath, Rayleigh fading), pilot-based channel estimation, and BER analysis. Built for educational use in wireless communications coursework.

## Features

- **QAM Modulation**: Gray-coded M-QAM (4, 16, 64, 256)
- **OFDM TX/RX Chain**: IFFT/FFT, cyclic prefix, pilot insertion, serial-to-parallel
- **Channel Models**: AWGN, static multipath, time-varying Rayleigh fading
- **Channel Estimation**: Least-squares pilot-based with linear interpolation
- **Zero-Forcing Equalization**
- **BER Simulation**: Sweep over SNR with configurable parameters
- **Interactive Dashboard**: Streamlit UI with constellation plots, BER curves, and time/frequency domain views

## Project Structure

```
ofdm_transceiver/
├── __init__.py          Package init
├── modulation.py        QAM modulation/demodulation
├── ofdm.py              OFDM TX/RX chain
├── channel.py           Channel models (AWGN, multipath, Rayleigh)
└── simulation.py        BER sweep engine
app.py                   Streamlit dashboard
assets/                  Generated output images
requirements.txt         Python dependencies
LICENSE                  MIT License
```

## Getting Started

### Prerequisites

- Python 3.9+
- Dependencies: numpy, scipy, matplotlib, streamlit

### Installation

```bash
pip install -r requirements.txt
```

### Run the Dashboard

```bash
streamlit run app.py
```

Or via Python module:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Results

### Constellation Diagrams

**Transmitted 16-QAM** — ideal constellation with Gray coding:

![TX Constellation](assets/constellation_tx.png)

**Received 16-QAM** — after AWGN channel (SNR=15dB) with OFDM demodulation and equalization:

![RX Constellation](assets/constellation_rx.png)

### BER Performance

BER vs SNR for QPSK over AWGN and multipath channels:

![BER Curve](assets/ber_curve.png)

### Time & Frequency Domain

OFDM time-domain signal showing the cyclic prefix between symbols:

![Time Domain](assets/time_domain.png)

OFDM spectrum showing the characteristic rectangular subcarrier shape:

![Spectrum](assets/spectrum.png)

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

Copyright (c) 2026 Sohan
