import numpy as np

_cache = {}


def get_constellation(M):
    if M in _cache:
        return _cache[M]

    n = int(np.sqrt(M))
    k = int(np.log2(M))
    levels = np.arange(-n + 1, n + 1, 2)
    gray_idx = np.arange(n) ^ (np.arange(n) >> 1)

    constellation = np.zeros(M, dtype=complex)
    bit_map = np.zeros((M, k), dtype=np.int8)

    pos = 0
    for i_idx in range(n):
        for q_idx in range(n):
            constellation[pos] = levels[i_idx] + 1j * levels[q_idx]
            i_gray = gray_idx[i_idx]
            q_gray = gray_idx[q_idx]
            for b in range(k // 2):
                bit_map[pos, b] = (i_gray >> (k // 2 - 1 - b)) & 1
                bit_map[pos, k // 2 + b] = (q_gray >> (k // 2 - 1 - b)) & 1
            pos += 1

    power = np.mean(np.abs(constellation) ** 2)
    constellation /= np.sqrt(power)

    _cache[M] = (constellation, bit_map)
    return constellation, bit_map


def modulate(bits, M):
    k = int(np.log2(M))
    constellation, bit_map = get_constellation(M)

    if len(bits) % k:
        pad = k - (len(bits) % k)
        bits = np.concatenate([bits, np.zeros(pad, dtype=np.int8)])

    groups = bits.reshape(-1, k)
    symbols = np.zeros(len(groups), dtype=complex)

    for i in range(M):
        mask = np.all(groups == bit_map[i], axis=1)
        symbols[mask] = constellation[i]

    return symbols


def demodulate(symbols, M):
    k = int(np.log2(M))
    constellation, bit_map = get_constellation(M)

    symbols_2d = symbols[:, np.newaxis]
    dist = np.abs(symbols_2d - constellation[np.newaxis, :]) ** 2
    idx = np.argmin(dist, axis=1)

    bits = bit_map[idx].ravel()
    return bits


def generate_bits(n):
    return np.random.randint(0, 2, size=n).astype(np.int8)
