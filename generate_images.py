import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ofdm_transceiver.modulation import get_constellation, modulate, demodulate, generate_bits
from ofdm_transceiver.ofdm import OFDMParams, ofdm_modulate, ofdm_demodulate, estimate_channel, equalize, extract_data
from ofdm_transceiver.channel import apply_channel
from ofdm_transceiver.simulation import ber_sweep
import os

os.makedirs("assets", exist_ok=True)

M = 16
k = int(np.log2(M))
params = OFDMParams(n_subcarriers=64, cp_length=16, pilot_spacing=4, n_symbols=10)
n_bits = params.n_data * params.n_symbols * k
bits = generate_bits(n_bits)
sym_tx = modulate(bits, M)
tx_sig, tx_grid = ofdm_modulate(sym_tx, params)

# 1. Constellation TX
fig, ax = plt.subplots(figsize=(6, 6))
ax.scatter(sym_tx.real, sym_tx.imag, s=15, alpha=0.7, c="blue")
ax.axhline(0, color="gray", lw=0.5); ax.axvline(0, color="gray", lw=0.5)
ax.grid(True, alpha=0.3); ax.set_xlabel("In-Phase"); ax.set_ylabel("Quadrature")
ax.set_title("16-QAM Transmitted Constellation"); ax.set_aspect("equal")
plt.tight_layout(); fig.savefig("assets/constellation_tx.png", dpi=150); plt.close(fig)

# 2. Constellation RX (AWGN 15dB)
rx_sig = apply_channel(tx_sig, 15, "AWGN")
grid_rx = ofdm_demodulate(rx_sig, params)
h_est = estimate_channel(grid_rx, params)
grid_eq = equalize(grid_rx, h_est, params)
sym_rx = extract_data(grid_eq, params)
fig, ax = plt.subplots(figsize=(6, 6))
ax.scatter(sym_rx.real, sym_rx.imag, s=15, alpha=0.7, c="red")
ax.axhline(0, color="gray", lw=0.5); ax.axvline(0, color="gray", lw=0.5)
ax.grid(True, alpha=0.3); ax.set_xlabel("In-Phase"); ax.set_ylabel("Quadrature")
ax.set_title("16-QAM Received Constellation (AWGN, SNR=15dB)"); ax.set_aspect("equal")
plt.tight_layout(); fig.savefig("assets/constellation_rx.png", dpi=150); plt.close(fig)

# 3. BER curve
snrs = np.linspace(0, 20, 11)
bers_awgn = ber_sweep(snrs, M=4, n_subcarriers=64, n_symbols=5, n_trials=3, channel_type="AWGN")
bers_mp = ber_sweep(snrs, M=4, n_subcarriers=64, n_symbols=5, n_trials=3, channel_type="Multipath")
fig, ax = plt.subplots(figsize=(8, 5))
ax.semilogy(snrs, bers_awgn, "o-", label="AWGN", c="blue")
ax.semilogy(snrs, bers_mp, "s--", label="Multipath", c="orange")
ax.grid(True, alpha=0.3); ax.set_xlabel("SNR (dB)"); ax.set_ylabel("BER")
ax.set_title("BER vs SNR — QPSK"); ax.legend()
plt.tight_layout(); fig.savefig("assets/ber_curve.png", dpi=150); plt.close(fig)

# 4. Time domain signal
fig, ax = plt.subplots(figsize=(10, 3))
n_plot = min(300, len(tx_sig))
ax.plot(np.arange(n_plot), tx_sig.real[:n_plot], label="I", alpha=0.8)
ax.plot(np.arange(n_plot), tx_sig.imag[:n_plot], label="Q", alpha=0.8)
ax.legend(); ax.grid(True, alpha=0.3); ax.set_xlabel("Sample"); ax.set_ylabel("Amplitude")
ax.set_title("OFDM Time Domain Signal")
plt.tight_layout(); fig.savefig("assets/time_domain.png", dpi=150); plt.close(fig)

# 5. Spectrum
fft_tx = np.fft.fftshift(np.fft.fft(tx_sig))
freq = np.linspace(-0.5, 0.5, len(fft_tx))
fig, ax = plt.subplots(figsize=(10, 3))
ax.plot(freq, 20 * np.log10(np.abs(fft_tx) + 1e-12))
ax.grid(True, alpha=0.3); ax.set_xlabel("Normalized Frequency"); ax.set_ylabel("Magnitude (dB)")
ax.set_title("OFDM Spectrum"); ax.set_xlim(-0.5, 0.5)
plt.tight_layout(); fig.savefig("assets/spectrum.png", dpi=150); plt.close(fig)

print("All images saved to assets/")
