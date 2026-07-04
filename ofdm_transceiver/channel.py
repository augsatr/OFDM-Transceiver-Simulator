import numpy as np


def add_awgn(signal, snr_db):
    signal_power = np.mean(np.abs(signal) ** 2)
    snr_linear = 10 ** (snr_db / 10)
    noise_power = signal_power / snr_linear
    noise = np.sqrt(noise_power / 2) * (
        np.random.randn(*signal.shape) + 1j * np.random.randn(*signal.shape)
    )
    return signal + noise


def apply_multipath(signal, sample_rate, delays, gains):
    output = np.zeros_like(signal, dtype=complex)
    for delay, gain in zip(delays, gains):
        d = int(np.round(delay * sample_rate))
        if d > 0 and d < len(signal):
            output[d:] += gain * signal[: len(signal) - d]
        elif d == 0:
            output += gain * signal
    return output


def rayleigh_channel(n_samples, fd, ts):
    n_osc = 8
    angles = (2 * np.pi * np.arange(1, n_osc + 1) - np.pi + np.random.uniform(0, 2 * np.pi, n_osc)) / (4 * n_osc)
    t = np.arange(n_samples) * ts
    h = np.zeros(n_samples, dtype=complex)
    for n in range(1, n_osc + 1):
        phi = np.random.uniform(0, 2 * np.pi)
        h += np.exp(1j * (2 * np.pi * fd * t * np.cos(angles[n - 1]) + phi))
    h *= 1.0 / np.sqrt(n_osc)
    return h


def apply_fading(signal, fd, ts):
    h = rayleigh_channel(len(signal), fd, ts)
    return signal * h


def apply_channel(signal, snr_db, channel_type="AWGN", sample_rate=1e6, delays=None, gains=None, fd=100):
    if channel_type in ("Multipath", "Rayleigh"):
        if delays is None:
            delays = np.array([0, 0.5e-6, 1.0e-6])
        if gains is None:
            gains = np.array([1.0, 0.5, 0.25])

    if channel_type == "AWGN":
        out = signal.copy()
    elif channel_type == "Multipath":
        out = apply_multipath(signal, sample_rate, delays, gains)
    elif channel_type == "Rayleigh":
        out = apply_fading(signal, fd, 1 / sample_rate)
        out = apply_multipath(out, sample_rate, delays, gains)
    else:
        out = signal.copy()

    out = add_awgn(out, snr_db)
    return out
