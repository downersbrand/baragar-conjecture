"""Independent U33 character filter. No original generator imports."""
from math import comb
import struct


def upper_rows(n):
    """Yield exact integer tuples in increasing BTCA2 column order."""
    if n < 3:
        raise ValueError("level must be >= 3")
    h = n // 2
    count = n - h
    weights = [comb(2*n-k-1, k) for k in range(count)]
    kernel = [1] + [-2 * (comb(2*k-2, k-1)//k) for k in range(1, count)]
    # For t=n the only noncentral Fourier modes are the two endpoints.
    central = comb(2*n, n)
    moments = []
    for a in range(count):
        b = n-a
        moments.append(central + 2*(-1)**b)
        central = central*(2*a+1)//(2*b-1)
    for row in range(h):
        spectrum = [w*m for w, m in zip(weights, moments[row:])]
        raw = [sum(kernel[k-i] * spectrum[i] for i in range(k+1))
               for k in range(count)]
        yield tuple(reversed(raw))
        t = n + row + 1
        base = comb(2*t, t) + 2*(-1)**n * comb(2*t, t-n)
        following = [base]
        for previous in moments:
            following.append(4*previous - following[-1])
        moments = following


def encode_row(row):
    size = max(((v if v >= 0 else ~v).bit_length()+8)//8 for v in row)
    return struct.pack("<I", size) + b"".join(
        v.to_bytes(size, "little", signed=True) for v in row)


def encode_header(n):
    return b"BTCU1\0\0\0" + struct.pack("<III", n, n//2, n-n//2)
