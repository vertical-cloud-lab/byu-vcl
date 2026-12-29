"""OneDrive's quickXorHash (160-bit, shift 11 per byte, length folded into the last 8 bytes), streamed with numpy,
plus a direct transcription of Microsoft's reference loop for cross-checking on small inputs."""
import base64, numpy as np
def qxh_file(path, chunk=1 << 26):
    acc = np.zeros(160, dtype=np.uint8); off = 0
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b: break
            a = np.frombuffer(b, dtype=np.uint8)
            pad = off % 160
            n = pad + len(a); tot = -(-n // 160) * 160
            buf = np.zeros(tot, dtype=np.uint8); buf[pad:pad + len(a)] = a
            acc ^= np.bitwise_xor.reduce(buf.reshape(-1, 160), axis=0)
            off += len(a)
    reg, M = 0, (1 << 160) - 1
    for r in range(160):
        v, s = int(acc[r]), (11 * r) % 160
        reg ^= ((v << s) | (v >> (160 - s))) & M if s else v
    out = bytearray(reg.to_bytes(20, "little"))
    L = off.to_bytes(8, "little")
    for i in range(8): out[12 + i] ^= L[i]
    return base64.b64encode(bytes(out)).decode()
def qxh_ref(data: bytes):
    cells = [0, 0, 0]; shift = 0
    vi, vo = shift // 64, shift % 64
    for i in range(min(len(data), 160)):
        last = vi == 2; bits = 32 if last else 64
        if vo <= bits - 8:
            for j in range(i, len(data), 160): cells[vi] ^= data[j] << vo
        else:
            i2 = 0 if last else vi + 1; low = bits - vo; x = 0
            for j in range(i, len(data), 160): x ^= data[j]
            cells[vi] ^= x << vo; cells[i2] ^= x >> low
        vo += 11
        while vo >= bits:
            vi = 0 if last else vi + 1; vo -= bits; last = vi == 2; bits = 32 if last else 64
    out = bytearray((cells[0] & (2**64-1)).to_bytes(8, "little") + (cells[1] & (2**64-1)).to_bytes(8, "little") + (cells[2] & (2**32-1)).to_bytes(4, "little"))
    L = len(data).to_bytes(8, "little")
    for i in range(8): out[12 + i] ^= L[i]
    return base64.b64encode(bytes(out)).decode()
if __name__ == "__main__":
    import os, tempfile, sys
    ok = True
    for n in (0, 1, 5, 159, 160, 161, 1000, 4097, 100003):
        d = os.urandom(n)
        with tempfile.NamedTemporaryFile(delete=False) as f: f.write(d)
        a, b = qxh_file(f.name, chunk=777), qxh_ref(d)
        ok &= a == b
        os.unlink(f.name)
    print("streamed == reference on random inputs:", ok, "| empty:", qxh_ref(b""))
