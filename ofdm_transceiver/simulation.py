import numpy as np
from .modulation import modulate, demodulate, generate_bits
from .ofdm import OFDMParams, ofdm_modulate, ofdm_demodulate, estimate_channel, equalize, extract_data
from .channel import apply_channel


def run_trial(params, M, snr_db, channel_type="AWGN"):
    k = int(np.log2(M))
    n_qam_symbols = params.n_data * params.n_symbols
    n_bits = n_qam_symbols * k

    bits = generate_bits(n_bits)
    symbols = modulate(bits, M)

    tx_signal, tx_grid = ofdm_modulate(symbols, params)

    rx_signal = apply_channel(tx_signal, snr_db, channel_type=channel_type)

    grid_rx = ofdm_demodulate(rx_signal, params)

    h_est = estimate_channel(grid_rx, params)
    grid_eq = equalize(grid_rx, h_est, params)

    rx_symbols = extract_data(grid_eq, params)

    rx_bits = demodulate(rx_symbols, M)

    errors = np.sum(bits != rx_bits)
    return errors / len(rx_bits)


def ber_sweep(
    snr_range,
    M=4,
    n_subcarriers=64,
    cp_length=16,
    pilot_spacing=4,
    n_symbols=10,
    channel_type="AWGN",
    n_trials=3,
):
    params = OFDMParams(
        n_subcarriers=n_subcarriers,
        cp_length=cp_length,
        pilot_spacing=pilot_spacing,
        n_symbols=n_symbols,
    )

    ber_values = []
    for snr in snr_range:
        bers = []
        for _ in range(n_trials):
            ber = run_trial(params, M, snr, channel_type)
            bers.append(ber)
        ber_values.append(np.mean(bers))

    return np.array(ber_values)
