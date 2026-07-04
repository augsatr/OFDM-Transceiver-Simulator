import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from ofdm_transceiver.modulation import get_constellation, modulate, demodulate, generate_bits
from ofdm_transceiver.ofdm import OFDMParams, ofdm_modulate, ofdm_demodulate, estimate_channel, equalize, extract_data
from ofdm_transceiver.channel import apply_channel
from ofdm_transceiver.simulation import ber_sweep

st.set_page_config(page_title="OFDM Transceiver Simulator", layout="wide")
st.title("OFDM Transceiver Simulator")

with st.sidebar:
    st.header("OFDM Parameters")
    M = st.selectbox("Modulation Order", [4, 16, 64, 256], index=0)
    n_subcarriers = st.slider("Subcarriers", 16, 256, 64, step=16)
    cp_length = st.slider("CP Length", 4, 64, 16, step=4)
    pilot_spacing = st.slider("Pilot Spacing", 2, 16, 4, step=2)
    n_symbols = st.slider("OFDM Symbols", 1, 20, 5)

    st.header("Channel")
    channel_type = st.selectbox("Channel Model", ["AWGN", "Multipath", "Rayleigh"])

    st.header("Constellation View")
    const_snr = st.slider("Constellation SNR (dB)", -10, 40, 25, key="const_snr")

    if st.button("Update Constellation", use_container_width=True):
        st.session_state.run_const = True

st.header("BER Sweep")
ber_snr_start = st.slider("SNR Start (dB)", -10, 15, 0, key="ber_start")
ber_snr_end = st.slider("SNR End (dB)", 5, 40, 20, key="ber_end")
ber_steps = st.slider("SNR Steps", 3, 20, 10, key="ber_steps")
ber_trials = st.slider("Trials per SNR", 1, 10, 3, key="ber_trials")

if st.button("Run BER Sweep", use_container_width=True, type="primary"):
    st.session_state.run_ber = True

tab1, tab2, tab3 = st.tabs(["Constellation", "BER Curve", "Time / Frequency Domain"])

k = int(np.log2(M))
params = OFDMParams(
    n_subcarriers=n_subcarriers,
    cp_length=cp_length,
    pilot_spacing=pilot_spacing,
    n_symbols=n_symbols,
)

with tab1:
    col1, col2 = st.columns(2)
    const_data = st.session_state.get("const_data", None)
    run_const = st.session_state.get("run_const", False) or not const_data

    if run_const:
        n_bits = params.n_data * n_symbols * k
        bits_tx = generate_bits(n_bits)
        symbols_tx = modulate(bits_tx, M)
        tx_signal, tx_grid = ofdm_modulate(symbols_tx, params)
        rx_signal = apply_channel(tx_signal, const_snr, channel_type=channel_type)
        grid_rx = ofdm_demodulate(rx_signal, params)
        h_est = estimate_channel(grid_rx, params)
        grid_eq = equalize(grid_rx, h_est, params)
        symbols_rx = extract_data(grid_eq, params)
        bits_rx = demodulate(symbols_rx, M)
        ber = np.mean(bits_tx[: len(bits_rx)] != bits_rx[: len(bits_tx)])
        const_data = {
            "tx": symbols_tx,
            "rx": symbols_rx,
            "ber": ber,
            "snr": const_snr,
        }
        st.session_state.const_data = const_data
        st.session_state.run_const = False

    with col1:
        st.subheader("Transmitted Constellation")
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.scatter(
            const_data["tx"].real, const_data["tx"].imag,
            s=10, alpha=0.6, c="blue"
        )
        ax.axhline(0, color="gray", lw=0.5)
        ax.axvline(0, color="gray", lw=0.5)
        ax.grid(True, alpha=0.3)
        ax.set_xlabel("In-Phase")
        ax.set_ylabel("Quadrature")
        ax.set_title(f"{M}-QAM TX Constellation")
        ax.set_aspect("equal")
        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader("Received Constellation")
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.scatter(
            const_data["rx"].real, const_data["rx"].imag,
            s=10, alpha=0.6, c="red"
        )
        ax.axhline(0, color="gray", lw=0.5)
        ax.axvline(0, color="gray", lw=0.5)
        ax.grid(True, alpha=0.3)
        ax.set_xlabel("In-Phase")
        ax.set_ylabel("Quadrature")
        ax.set_title(f"{M}-QAM RX Constellation (SNR={const_data['snr']}dB)")
        ax.set_aspect("equal")
        st.pyplot(fig)
        plt.close(fig)

    st.metric("Bit Error Rate", f"{const_data['ber']:.6f}")

with tab2:
    run_ber = st.session_state.get("run_ber", False)
    ber_results = st.session_state.get("ber_results", None)

    if run_ber or ber_results is None:
        with st.spinner("Running BER sweep..."):
            snr_range = np.linspace(ber_snr_start, ber_snr_end, ber_steps)
            bers = ber_sweep(
                snr_range, M=M, n_subcarriers=n_subcarriers,
                cp_length=cp_length, pilot_spacing=pilot_spacing,
                n_symbols=n_symbols, n_trials=ber_trials,
                channel_type=channel_type,
            )
            ber_results = {"snr": snr_range, "ber": bers}
            st.session_state.ber_results = ber_results
            st.session_state.run_ber = False

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.semilogy(ber_results["snr"], ber_results["ber"], "o-", c="blue")
    ax.grid(True, alpha=0.3)
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel("BER")
    ax.set_title(f"BER vs SNR — {M}-QAM, {channel_type} Channel")
    ax.set_xlim(ber_results["snr"].min(), ber_results["snr"].max())
    st.pyplot(fig)
    plt.close(fig)

    st.caption(f"Min BER: {ber_results['ber'].min():.2e} @ {ber_results['snr'][np.argmin(ber_results['ber'])]:.1f} dB")

with tab3:
    col1, col2 = st.columns(2)

    n_bits_td = params.n_data * n_symbols * k
    bits_td = generate_bits(n_bits_td)
    symbols_td = modulate(bits_td, M)
    tx_signal_td, tx_grid_td = ofdm_modulate(symbols_td, params)

    plot_snr = st.slider("Time Domain SNR", -10, 40, 20, key="td_snr")
    rx_signal_td = apply_channel(tx_signal_td, plot_snr, channel_type=channel_type)

    with col1:
        st.subheader("TX Signal (Time Domain)")
        fig, ax = plt.subplots(figsize=(8, 3))
        n_plot = min(200, len(tx_signal_td))
        ax.plot(np.arange(n_plot), tx_signal_td.real[:n_plot], label="I", alpha=0.8)
        ax.plot(np.arange(n_plot), tx_signal_td.imag[:n_plot], label="Q", alpha=0.8)
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_xlabel("Sample")
        ax.set_ylabel("Amplitude")
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("TX Spectrum")
        fft_tx = np.fft.fftshift(np.fft.fft(tx_signal_td))
        freq = np.linspace(-0.5, 0.5, len(fft_tx))
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.plot(freq, 20 * np.log10(np.abs(fft_tx) + 1e-12))
        ax.grid(True, alpha=0.3)
        ax.set_xlabel("Normalized Frequency")
        ax.set_ylabel("Magnitude (dB)")
        ax.set_xlim(-0.5, 0.5)
        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader("RX Signal (Time Domain)")
        fig, ax = plt.subplots(figsize=(8, 3))
        n_plot = min(200, len(rx_signal_td))
        ax.plot(np.arange(n_plot), rx_signal_td.real[:n_plot], label="I", alpha=0.8)
        ax.plot(np.arange(n_plot), rx_signal_td.imag[:n_plot], label="Q", alpha=0.8)
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_xlabel("Sample")
        ax.set_ylabel("Amplitude")
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("RX Spectrum")
        fft_rx = np.fft.fftshift(np.fft.fft(rx_signal_td))
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.plot(freq, 20 * np.log10(np.abs(fft_rx) + 1e-12))
        ax.grid(True, alpha=0.3)
        ax.set_xlabel("Normalized Frequency")
        ax.set_ylabel("Magnitude (dB)")
        ax.set_xlim(-0.5, 0.5)
        st.pyplot(fig)
        plt.close(fig)

st.sidebar.markdown("---")
st.sidebar.info(
    f"**Config:** {n_subcarriers}-subcarrier OFDM, "
    f"CP={cp_length}, {M}-QAM, {channel_type}"
)
