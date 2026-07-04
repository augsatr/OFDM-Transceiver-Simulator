import numpy as np
from dataclasses import dataclass, field


@dataclass
class OFDMParams:
    n_subcarriers: int = 64
    cp_length: int = 16
    pilot_spacing: int = 4
    n_symbols: int = 1
    pilot_value: complex = 1.0 + 0.0j

    def __post_init__(self):
        self.pilot_subcarriers = np.arange(0, self.n_subcarriers, self.pilot_spacing)
        self.data_subcarriers = np.setdiff1d(
            np.arange(self.n_subcarriers), self.pilot_subcarriers
        )
        self.n_data = len(self.data_subcarriers)
        self.n_pilots = len(self.pilot_subcarriers)


def ofdm_modulate(symbols, params):
    n_data = params.n_data
    n_sym = params.n_symbols

    if len(symbols) != n_data * n_sym:
        raise ValueError(
            f"Expected {n_data * n_sym} symbols, got {len(symbols)}"
        )

    data_grid = symbols.reshape(n_data, n_sym)

    grid = np.zeros((params.n_subcarriers, n_sym), dtype=complex)
    grid[params.data_subcarriers, :] = data_grid
    grid[params.pilot_subcarriers, :] = params.pilot_value

    time_grid = np.fft.ifft(grid, axis=0) * np.sqrt(params.n_subcarriers)

    cp = time_grid[-params.cp_length :, :]
    time_with_cp = np.vstack([cp, time_grid])

    signal = time_with_cp[:, 0]
    for s in range(1, n_sym):
        signal = np.concatenate([signal, time_with_cp[:, s]])

    return signal, grid


def ofdm_demodulate(signal, params, channel_estimates=None):
    sym_len = params.n_subcarriers + params.cp_length
    n_sym = len(signal) // sym_len

    time_with_cp = signal[: sym_len * n_sym].reshape(sym_len, n_sym, order="F")
    time_grid = time_with_cp[params.cp_length :, :]

    grid_rx = np.fft.fft(time_grid, axis=0) / np.sqrt(params.n_subcarriers)
    return grid_rx


def estimate_channel(grid_rx, params):
    rx_pilots = grid_rx[params.pilot_subcarriers, :]
    tx_pilots = params.pilot_value * np.ones_like(rx_pilots)
    h_pilot = rx_pilots / tx_pilots

    h_est = np.ones((params.n_subcarriers, params.n_symbols), dtype=complex)

    if params.n_pilots >= 2:
        from scipy.interpolate import interp1d

        for s in range(params.n_symbols):
            f = interp1d(
                params.pilot_subcarriers,
                h_pilot[:, s],
                kind="linear",
                fill_value="extrapolate",
            )
            h_est[:, s] = f(np.arange(params.n_subcarriers))

    return h_est


def equalize(grid_rx, channel_estimate, params):
    return grid_rx / channel_estimate


def extract_data(grid_eq, params):
    data = grid_eq[params.data_subcarriers, :]
    return data.ravel()
