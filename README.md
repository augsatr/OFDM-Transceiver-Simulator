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

## How It Works — OFDM Theory

OFDM divides a high-rate data stream into multiple lower-rate sub-streams transmitted over orthogonal subcarriers. Key principles:

1. **Serial-to-Parallel**: Incoming QAM symbols are split across N subcarriers
2. **IFFT**: Converts frequency-domain symbols to time-domain samples (creates orthogonality)
3. **Cyclic Prefix (CP)**: A copy of the end of each symbol is prepended to combat inter-symbol interference (ISI) from multipath
4. **Parallel-to-Serial**: Time-domain samples are concatenated and transmitted
5. **Receiver**: Performs the inverse operations — CP removal, FFT, channel estimation, equalization, and demodulation

The orthogonality of subcarriers allows each to be independently equalized with a simple single-tap equalizer in the frequency domain.

## Project Structure

```
ofdm_transceiver/
├── __init__.py          Package init
├── modulation.py        QAM modulation/demodulation
├── ofdm.py              OFDM TX/RX chain
├── channel.py           Channel models (AWGN, multipath, Rayleigh)
└── simulation.py        BER sweep engine
app.py                   Streamlit dashboard
generate_images.py       Script to regenerate result images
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

## Usage — Code Examples

### Modulate and Demodulate QAM

```python
from ofdm_transceiver.modulation import modulate, demodulate, generate_bits
import numpy as np

bits = generate_bits(960)
symbols = modulate(bits, M=16)          # 16-QAM modulation
bits_recovered = demodulate(symbols, M=16)
ber = np.mean(bits != bits_recovered)   # Should be 0 (no noise)
```

### Run a Full OFDM Simulation

```python
from ofdm_transceiver.ofdm import OFDMParams, ofdm_modulate, ofdm_demodulate, estimate_channel, equalize, extract_data
from ofdm_transceiver.modulation import modulate, generate_bits
from ofdm_transceiver.channel import add_awgn

params = OFDMParams(n_subcarriers=64, cp_length=16, pilot_spacing=4, n_symbols=10)
bits = generate_bits(params.n_data * params.n_symbols * 4)
symbols = modulate(bits, M=16)

tx_signal, tx_grid = ofdm_modulate(symbols, params)
rx_signal = add_awgn(tx_signal, snr_db=15)
grid_rx = ofdm_demodulate(rx_signal, params)
h_est = estimate_channel(grid_rx, params)
grid_eq = equalize(grid_rx, h_est, params)
rx_symbols = extract_data(grid_eq, params)
```

### Run a BER Sweep

```python
from ofdm_transceiver.simulation import ber_sweep
import numpy as np

snrs = np.linspace(0, 20, 11)
bers = ber_sweep(snrs, M=4, n_subcarriers=64, n_symbols=5, n_trials=5, channel_type="AWGN")
```

## Parameter Reference

| Parameter | Default | Description |
|-----------|---------|-------------|
| `n_subcarriers` | 64 | Total number of OFDM subcarriers (FFT size) |
| `cp_length` | 16 | Cyclic prefix length in samples (typically N/4) |
| `pilot_spacing` | 4 | Every Nth subcarrier is a pilot for channel estimation |
| `n_symbols` | 1 | Number of OFDM symbols per frame |
| `M` | 4 | QAM modulation order (4, 16, 64, 256) |
| `pilot_value` | 1+0j | Known pilot symbol value |

## Channel Models

### AWGN
Adds white Gaussian noise with variance `sigma^2 = P_signal / SNR_linear`. The noise power is split equally between I and Q components.

### Multipath
A static frequency-selective channel modeled as a tapped delay line:
```
y(t) = sum(gain_i * x(t - delay_i))
```
Default: 3 taps at 0µs (0dB), 0.5µs (-3dB), 1.0µs (-6dB).

### Rayleigh (Time-Varying Fading)
Uses the sum-of-sinusoids (Jakes-like) method to generate correlated Rayleigh fading coefficients at a given Doppler frequency `fd`. Combined with multipath delays for a complete frequency-selective time-varying channel.

## Simulation Details

- **Bits per trial**: Determined automatically by `n_data * n_symbols * log2(M)`
- **BER calculation**: Bit-error count divided by total bits transmitted
- **Multiple trials**: Averaged across `n_trials` independent runs at each SNR
- **Channel estimation**: LS estimate at pilot positions, linearly interpolated across all subcarriers
- **Equalization**: Zero-forcing (`X_est = Y / H_est`)

## Results

### Constellation Diagrams

**Transmitted 16-QAM** — ideal constellation with Gray coding:

![TX Constellation](assets/constellation_tx.png)

**Received 16-QAM** — after AWGN channel (SNR=15dB) with OFDM demodulation and equalization:

![RX Constellation](assets/constellation_rx.png)

### BER Performance

BER vs SNR for QPSK over AWGN and multipath channels. The multipath channel causes a performance penalty due to frequency-selective fading:

![BER Curve](assets/ber_curve.png)

### Time & Frequency Domain

OFDM time-domain signal showing individual symbol boundaries and the cyclic prefix between symbols:

![Time Domain](assets/time_domain.png)

OFDM spectrum with sinc-shaped subcarriers and the characteristic rectangular passband:

![Spectrum](assets/spectrum.png)

## Future Work

- **MMSE equalization** for improved performance in low-SNR / deep-fade conditions
- **Turbo/LDPC channel coding** with soft-decision demapping
- **MIMO-OFDM** extension with spatial multiplexing
- **Synchronization** algorithms (STO, CFO estimation and correction)
- **Higher-order modulation** with bit-interleaved coded modulation (BICM)
- **Real-time simulation** using GPU acceleration (CuPy)

## References

- Goldsmith, A. *Wireless Communications*. Cambridge University Press, 2005.
- Proakis, J. & Salehi, M. *Digital Communications*, 5th ed. McGraw-Hill, 2007.
- Tse, D. & Viswanath, P. *Fundamentals of Wireless Communication*. Cambridge University Press, 2005.
- 3GPP TS 38.211: NR Physical Channels and Modulation (5G-NR OFDM specification).

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

Copyright (c) 2026 Sohan
