<p align="center">
  <h1 align="center">OFDM Transceiver Simulator</h1>
  <p align="center">
    A comprehensive OFDM communication chain simulation in Python
    <br />
    <a href="https://github.com/augsatr/OFDM-Transceiver-Simulator"><strong>Explore the docs »</strong></a>
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9%2B-blue?style=flat-square&logo=python" alt="Python 3.9+"/>
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="MIT License"/>
  <img src="https://img.shields.io/badge/status-active-brightgreen?style=flat-square" alt="Active"/>
</p>

---

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Parameters](#parameters)
- [Channel Models](#channel-models)
- [Simulation Methodology](#simulation-methodology)
- [Results](#results)
- [Roadmap](#roadmap)
- [References](#references)
- [License](#license)

---

## Overview

This project implements a complete OFDM (Orthogonal Frequency Division Multiplexing) transceiver chain in pure Python. It covers the entire physical-layer signal processing pipeline: random bit generation, Gray-coded QAM mapping, OFDM modulation (IFFT, cyclic prefix, pilot insertion), channel transmission (AWGN, multipath, Rayleigh fading), pilot-based channel estimation, zero-forcing equalization, OFDM demodulation, and BER analysis.

An interactive [Streamlit](https://streamlit.io/) dashboard provides real-time visualization of constellation diagrams, BER curves, and time/frequency-domain signals, making it suitable for both learning and demonstration.

---

## Architecture

```
                          ┌──────────────────────────────────────────────────┐
                          │                  TRANSMITTER                     │
                          │  Bits → QAM Mapper → S/P → Pilot Insertion →    │
                          │  IFFT → CP Insertion → P/S → Time Signal        │
                          └──────────┬───────────────────────────────────────┘
                                     │
                                     ▼
                          ┌──────────────────────┐
                          │       CHANNEL         │
                          │  AWGN / Multipath /   │
                          │  Rayleigh Fading      │
                          └──────────┬────────────┘
                                     │
                                     ▼
                          ┌──────────────────────────────────────────────────┐
                          │                  RECEIVER                       │
                          │  Time Signal → S/P → CP Removal → FFT →        │
                          │  Pilot Extraction → Channel Est. → Equalization │
                          │  → P/S → QAM Demapper → Bits                    │
                          └──────────────────────────────────────────────────┘
```

The simulation is organized into four modules:

| Module | File | Responsibility |
|--------|------|---------------|
| **Modulation** | `modulation.py` | M-QAM constellation generation, bit-to-symbol mapping, hard-decision demapping |
| **OFDM Engine** | `ofdm.py` | Frame construction, IFFT/FFT, CP management, pilot-based channel estimation, equalization |
| **Channel** | `channel.py` | AWGN noise injection, tapped-delay-line multipath, Jakes-like Rayleigh fading |
| **Simulation** | `simulation.py` | Trial execution, BER computation, SNR sweeps with configurable parameters |

---

## Features

| Category | Details |
|----------|---------|
| **Modulation** | Gray-coded QPSK, 16-QAM, 64-QAM, 256-QAM with normalized unit-power constellations |
| **OFDM** | Arbitrary FFT size, configurable cyclic prefix, comb-type pilot pattern with LS estimation and linear interpolation |
| **Channel Models** | Additive white Gaussian noise (AWGN), frequency-selective multipath (tapped delay line), time-varying Rayleigh fading (Jakes sum-of-sinusoids) |
| **Equalization** | Zero-forcing (ZF) frequency-domain single-tap equalizer |
| **BER Analysis** | Monte Carlo simulation with configurable SNR range, multiple trials per SNR point, and automated averaging |
| **Visualization** | Streamlit dashboard with TX/RX constellation plots, BER curves, time-domain waveforms, and power spectrum |
| **Extensibility** | Modular design allows swapping components (e.g., MMSE equalizer, LDPC coding) with minimal changes |

---

## Getting Started

### Prerequisites

- Python 3.9 or later
- [NumPy](https://numpy.org/), [SciPy](https://scipy.org/), [Matplotlib](https://matplotlib.org/), [Streamlit](https://streamlit.io/)

### Installation

```bash
pip install -r requirements.txt
```

### Launch the Dashboard

```bash
# Using the streamlit command (if on PATH)
streamlit run app.py

# Or via the Python module
python -m streamlit run app.py
```

Navigate to `http://localhost:8501` in your browser.

### Verify the Installation

```bash
python -c "from ofdm_transceiver import modulation, ofdm, channel, simulation; print('All modules loaded successfully.')"
```

---

## Usage

### QAM Modulation (Standalone)

```python
from ofdm_transceiver.modulation import modulate, demodulate, generate_bits

bits = generate_bits(960)              # 960 random bits
symbols = modulate(bits, M=16)         # 16-QAM → 240 complex symbols
recovered = demodulate(symbols, M=16)  # Hard-decision demapping
assert (bits == recovered).all()       # Noiseless round-trip
```

### End-to-End OFDM Frame

```python
from ofdm_transceiver.ofdm import OFDMParams, ofdm_modulate, ofdm_demodulate, \
    estimate_channel, equalize, extract_data
from ofdm_transceiver.modulation import modulate, generate_bits
from ofdm_transceiver.channel import add_awgn

params = OFDMParams(n_subcarriers=64, cp_length=16, pilot_spacing=4, n_symbols=10)
bits = generate_bits(params.n_data * params.n_symbols * 4)  # 1920 bits for 16-QAM
symbols = modulate(bits, M=16)

tx_signal, _ = ofdm_modulate(symbols, params)
rx_signal = add_awgn(tx_signal, snr_db=15)

grid_rx = ofdm_demodulate(rx_signal, params)
h_est = estimate_channel(grid_rx, params)
grid_eq = equalize(grid_rx, h_est, params)
rx_symbols = extract_data(grid_eq, params)
```

### BER Sweep

```python
from ofdm_transceiver.simulation import ber_sweep
import numpy as np

snr_range = np.linspace(0, 20, 11)
ber = ber_sweep(snr_range, M=4, n_subcarriers=64, n_symbols=5,
                n_trials=5, channel_type="AWGN")
```

---

## Parameters

### OFDM Configuration (`OFDMParams`)

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `n_subcarriers` | 64 | 16–1024 | FFT size / total number of subcarriers |
| `cp_length` | 16 | 4–256 | Cyclic prefix length in time samples |
| `pilot_spacing` | 4 | 2–16 | Subcarrier interval between pilots (comb pattern) |
| `n_symbols` | 1 | 1–∞ | OFDM symbols per frame |
| `pilot_value` | `1+0j` | — | Known complex value transmitted on pilot subcarriers |

### Simulation Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `M` | 4 | QAM order (4, 16, 64, 256 → 2, 4, 6, 8 bits/symbol) |
| `snr_db` | 20 | Signal-to-noise ratio in decibels |
| `channel_type` | `"AWGN"` | One of `"AWGN"`, `"Multipath"`, `"Rayleigh"` |
| `n_trials` | 3 | Number of independent trials averaged per SNR point |

---

## Channel Models

### AWGN

Adds complex circularly-symmetric Gaussian noise with variance adjusted to achieve the target SNR:

```
σ² = P_signal / 10^(SNR_dB / 10)
```

### Multipath (Frequency-Selective)

Static tapped-delay-line model with configurable delays and gains:

```
y[n] = Σᵢ gᵢ · x[n - τᵢ]
```

Default configuration:

| Tap | Delay | Gain (linear) | Gain (dB) |
|-----|-------|---------------|-----------|
| 1 | 0.0 µs | 1.00 | 0.0 |
| 2 | 0.5 µs | 0.50 | −3.0 |
| 3 | 1.0 µs | 0.25 | −6.0 |

### Rayleigh Fading (Time- & Frequency-Selective)

Employs the sum-of-sinusoids method (Jakes' model) to generate correlated complex Gaussian fading coefficients:

```
h(t) = (1/√N) · Σₙ exp(j[2πf_d t cos(αₙ) + φₙ])
```

where `αₙ` and `φₙ` are randomized angles. The resulting channel is both time-varying (controlled by Doppler frequency `f_d`) and frequency-selective (via the multipath tap delays).

---

## Simulation Methodology

| Aspect | Detail |
|--------|--------|
| **Bit Allocation** | Frame size is computed as `n_data × n_symbols × log₂(M)`, ensuring every OFDM frame is fully populated |
| **BER Calculation** | `BER = (number of bit errors) / (total bits transmitted)` |
| **Statistical Reliability** | Multiple independent trials at each SNR point are averaged to reduce variance |
| **Channel Estimation** | Least-squares estimate at pilot subcarriers: `Ĥₚ = Yₚ / Xₚ`; linear interpolation (via `scipy.interpolate.interp1d`) across all subcarriers |
| **Equalization** | Zero-forcing: `X̂[k] = Y[k] / Ĥ[k]` |

---

## Results

### Constellation Diagrams

| Transmitted (16-QAM) | Received (SNR = 15 dB, AWGN) |
|----------------------|-------------------------------|
| ![TX Constellation](assets/constellation_tx.png) | ![RX Constellation](assets/constellation_rx.png) |

### BER Performance

QPSK over AWGN and multipath channels. The frequency selectivity of the multipath channel introduces an irreducible error floor at high SNR.

![BER Curve](assets/ber_curve.png)

### Time & Frequency Domain

| Time-Domain Waveform | Power Spectrum |
|----------------------|----------------|
| ![Time Domain](assets/time_domain.png) | ![Spectrum](assets/spectrum.png) |

The time-domain plot shows the concatenated OFDM symbols with visible cyclic prefix guard intervals. The spectrum displays the characteristic rectangular passband of an OFDM signal with sinc-shaped subcarriers.

---

## Roadmap

- **MMSE equalization** — improved noise resilience in low-SNR and deep-fade scenarios
- **Channel coding** — convolutional / LDPC / turbo codes with soft-input Viterbi or iterative decoding
- **MIMO-OFDM** — spatial multiplexing and Alamouti STBC
- **Synchronization** — symbol timing offset (STO) and carrier frequency offset (CFO) estimation and correction
- **Soft demapping** — log-likelihood ratio (LLR) computation for coded systems
- **GPU acceleration** — CuPy-based batched simulations for faster BER sweeps

---

## References

1. A. Goldsmith, *Wireless Communications*. Cambridge University Press, 2005.
2. J. Proakis and M. Salehi, *Digital Communications*, 5th ed. McGraw-Hill, 2007.
3. D. Tse and P. Viswanath, *Fundamentals of Wireless Communication*. Cambridge University Press, 2005.
4. 3GPP TS 38.211, *NR Physical Channels and Modulation* (Release 17).

---

## License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for more information.

Copyright © 2026 Sohan
