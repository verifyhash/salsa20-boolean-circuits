#!/usr/bin/env python3
"""
Zero-dependency independent verifier for VerifyHash Salsa20 Boolean circuits
(Salsa20/20 Block384, Salsa20/20 State512, Salsa20/12 eSTREAM Block384, HSalsa20 Block384).

Checks every circuit for:
  1. SHA-256 integrity, filename tag parity, and exact circuits/index.json match
  2. Strictly 2-input {AND, XOR, XNOR} basis (0 NOT gates), acyclic topology, 0 dead gates
  3. Exact gate count, AND/XOR/XNOR tallies, Gate-Depth (GD), and AND-Depth (AD)
  4. Official Bernstein Salsa20 spec quarterround/doubleround KATs + libsodium-matched
     Salsa20/20, Salsa20/12, and HSalsa20 KATs + 256-vector bitsliced evaluation
  5. Cross-mode functional equivalence across all Pareto points of each variant
  6. Last-gate must-fail mutation negative control
"""
import hashlib
import json
import os
import random
import re
import struct

SIGMA = b"expand 32-byte k"
SIGMA_W = list(struct.unpack("<4I", SIGMA))

TAG_RE = re.compile(r"_g(\d+)_a(\d+)_gd(\d+)_ad(\d+)\.slp$")


def rotl32(v, k):
    return ((v << k) | (v >> (32 - k))) & 0xFFFFFFFF


def salsa20_qr(y0, y1, y2, y3):
    z1 = y1 ^ rotl32((y0 + y3) & 0xFFFFFFFF, 7)
    z2 = y2 ^ rotl32((z1 + y0) & 0xFFFFFFFF, 9)
    z3 = y3 ^ rotl32((z2 + z1) & 0xFFFFFFFF, 13)
    z0 = y0 ^ rotl32((z3 + z2) & 0xFFFFFFFF, 18)
    return z0, z1, z2, z3


def salsa20_doubleround(x):
    y = list(x)
    # Columnround
    y[0], y[4], y[8], y[12] = salsa20_qr(y[0], y[4], y[8], y[12])
    y[5], y[9], y[13], y[1] = salsa20_qr(y[5], y[9], y[13], y[1])
    y[10], y[14], y[2], y[6] = salsa20_qr(y[10], y[14], y[2], y[6])
    y[15], y[3], y[7], y[11] = salsa20_qr(y[15], y[3], y[7], y[11])
    # Rowround
    y[0], y[1], y[2], y[3] = salsa20_qr(y[0], y[1], y[2], y[3])
    y[5], y[6], y[7], y[4] = salsa20_qr(y[5], y[6], y[7], y[4])
    y[10], y[11], y[8], y[9] = salsa20_qr(y[10], y[11], y[8], y[9])
    y[15], y[12], y[13], y[14] = salsa20_qr(y[15], y[12], y[13], y[14])
    return y


def salsa20_state_from_key_in(key32, in16):
    k = struct.unpack("<8I", key32)
    n = struct.unpack("<4I", in16)
    return [
        SIGMA_W[0], k[0], k[1], k[2],
        k[3], SIGMA_W[1], n[0], n[1],
        n[2], n[3], SIGMA_W[2], k[4],
        k[5], k[6], k[7], SIGMA_W[3],
    ]


def salsa20_core(init_words, rounds=20, hsalsa=False):
    z = list(init_words)
    for _ in range(rounds // 2):
        z = salsa20_doubleround(z)
    if hsalsa:
        return [z[0], z[5], z[10], z[15], z[6], z[7], z[8], z[9]]
    return [(z[i] + init_words[i]) & 0xFFFFFFFF for i in range(16)]


def check_reference_kats():
    # 1. Bernstein Salsa20 specification Section 3 quarterround(1, 0, 0, 0)
    assert salsa20_qr(1, 0, 0, 0) == (0x08008145, 0x00000080, 0x00010200, 0x20500000)

    # 2. Bernstein Salsa20 specification Section 6 doubleround(1, 0, ..., 0)
    dr_exp = [
        0x8186A22D, 0x0040A284, 0x82479210, 0x06929051,
        0x08000090, 0x02402200, 0x00004000, 0x00800000,
        0x00010200, 0x20400000, 0x08008104, 0x00000000,
        0x20500000, 0xA0000040, 0x0008180A, 0x612A8020,
    ]
    assert salsa20_doubleround([1] + [0] * 15) == dr_exp

    # 3. Salsa20/20, Salsa20/12, HSalsa20 KATs (cross-checked against libsodium)
    k0, n0 = bytes(32), bytes(16)
    out20_0 = struct.pack("<16I", *salsa20_core(salsa20_state_from_key_in(k0, n0), 20, False))
    assert out20_0.hex() == (
        "9a97f65b9b4c721b960a672145fca8d4e32e67f9111ea979ce9c4826806aeee6"
        "3de9c0da2bd7f91ebcb2639bf989c6251b29bf38d39a9bdce7c55f4b2ac12a39"
    )
    out12_0 = struct.pack("<16I", *salsa20_core(salsa20_state_from_key_in(k0, n0), 12, False))
    assert out12_0.hex() == (
        "bd78a2f8118a563c761db4f2fbe055da97f90988d27594d9c5dfd13a3efeaa3f"
        "68f0d2564850adf5017433968e4b3405ac49a39532124fcd6f47e415c7028a83"
    )
    outh_0 = struct.pack("<8I", *salsa20_core(salsa20_state_from_key_in(k0, n0), 20, True))
    assert outh_0.hex() == "351f86faa3b988468a850122b65b0acece9c4826806aeee63de9c0da2bd7f91e"

    k_seq = bytes(range(32))
    out20_seq = struct.pack("<16I", *salsa20_core(salsa20_state_from_key_in(k_seq, n0), 20, False))
    assert out20_seq.hex() == (
        "b580f7671c76e5f7441af87c146d6b513910dc8b4146ef1b3211cf12af4a4b49"
        "e5c874b3ef4f85e7d7ed539ffeba73eb73e0cca74fbd306d8aa716c7783e89af"
    )

    k_1_32 = bytes(range(1, 33))
    n_pi = bytes([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9, 3])
    assert struct.pack("<16I", *salsa20_core(salsa20_state_from_key_in(k_1_32, n_pi), 20, False))[:16].hex() == "e0ba1d2e712ae0e90aacc5650094d045"
    assert struct.pack("<16I", *salsa20_core(salsa20_state_from_key_in(k_1_32, n_pi), 12, False))[:16].hex() == "b08eef02667ec50468d76b75c2a7752e"
    assert struct.pack("<8I", *salsa20_core(salsa20_state_from_key_in(k_1_32, n_pi), 20, True))[:16].hex() == "7b42adccfb2e9c30c68cea4a1b9c62dc"


def parse_slp(path):
    gates = []
    in_slp = False
    with open(path) as f:
        for line in f:
            s = line.strip()
            if s == "begin SLP":
                in_slp = True
                continue
            if s == "end SLP":
                break
            if not in_slp or not s or s.startswith("#"):
                continue
            op, out, a, b = s.split()
            assert op in ("AND", "XOR", "XNOR"), f"Forbidden op {op}"
            gates.append((op, out, a, b))
    return gates


def make_test_vectors(fixed_const, nvec=256):
    rng = random.Random(20261212)
    states = []
    inputs = []

    kats = [
        (bytes(32), bytes(16)),
        (bytes(range(32)), bytes(16)),
        (bytes(range(1, 33)), bytes([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9, 3])),
    ]
    for k_b, n_b in kats:
        st = salsa20_state_from_key_in(k_b, n_b)
        states.append(st)
        if fixed_const:
            inputs.append(list(struct.unpack("<8I", k_b)) + list(struct.unpack("<4I", n_b)))
        else:
            inputs.append(st)

    while len(states) < nvec:
        if fixed_const:
            kw = [rng.getrandbits(32) for _ in range(8)]
            nw = [rng.getrandbits(32) for _ in range(4)]
            st = [
                SIGMA_W[0], kw[0], kw[1], kw[2],
                kw[3], SIGMA_W[1], nw[0], nw[1],
                nw[2], nw[3], SIGMA_W[2], kw[4],
                kw[5], kw[6], kw[7], SIGMA_W[3],
            ]
            states.append(st)
            inputs.append(kw + nw)
        else:
            st = [rng.getrandbits(32) for _ in range(16)]
            states.append(st)
            inputs.append(st)

    return states, inputs


def check_circuit(entry, root, nvec=256):
    path = os.path.join(root, entry["file"])
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    assert sha == entry["sha256"], f"SHA256 mismatch for {entry['name']}"

    m = TAG_RE.search(entry["file"])
    assert m is not None, f"Filename missing metric tags: {entry['file']}"
    tg, ta, tgd, tad = map(int, m.groups())

    gates = parse_slp(path)
    fc = entry["fixed_const"]
    rds = entry["rounds"]
    hs = entry["hsalsa"]
    n_in = entry["inputs"]
    n_out = entry["outputs"]
    in_names = (
        [f"k{i+1}" for i in range(256)] + [f"n{i+1}" for i in range(128)]
        if fc
        else [f"x{i+1}" for i in range(512)]
    )
    assert len(in_names) == n_in
    out_names = [f"y{i+1}" for i in range(n_out)]

    gd = {nm: 0 for nm in in_names}
    ad = {nm: 0 for nm in in_names}
    cnt = {"AND": 0, "XOR": 0, "XNOR": 0}
    producers = {}
    for op, out, a, b in gates:
        assert a in gd and b in gd, f"Undefined wire {a}/{b} in {entry['name']}"
        assert out not in gd, f"Redefined wire {out} in {entry['name']}"
        cnt[op] += 1
        gd[out] = max(gd[a], gd[b]) + 1
        ad[out] = max(ad[a], ad[b]) + (1 if op == "AND" else 0)
        producers[out] = (a, b)

    live = set(out_names)
    stack = list(out_names)
    while stack:
        w = stack.pop()
        if w in producers:
            a, b = producers[w]
            if a not in live:
                live.add(a)
                stack.append(a)
            if b not in live:
                live.add(b)
                stack.append(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    max_gd = max(gd[w] for w in out_names)
    max_ad = max(ad[w] for w in out_names)

    assert len(gates) == entry["total_gates"] == tg
    assert cnt["AND"] == entry["and"] == ta
    assert cnt["XOR"] == entry["xor"]
    assert cnt["XNOR"] == entry["xnor"]
    assert entry["not"] == 0
    assert max_gd == entry["gate_depth"] == tgd
    assert max_ad == entry["and_depth"] == tad
    assert dead == entry["dead_gates"] == 0
    if not fc:
        assert cnt["XNOR"] == 0, f"Pure State512 circuit {entry['name']} has XNOR gates!"

    states, inputs = make_test_vectors(fc, nvec=nvec)
    exps = [salsa20_core(s, rounds=rds, hsalsa=hs) for s in states]
    n_out_words = n_out // 32

    def eval_circuit(mutate_last=False):
        env = {nm: 0 for nm in in_names}
        for k in range(nvec):
            bit = 1 << k
            for w, val in enumerate(inputs[k]):
                for b in range(32):
                    if (val >> b) & 1:
                        env[in_names[w * 32 + b]] |= bit
        mask = (1 << nvec) - 1
        last = len(gates) - 1
        for idx, (op, out, a, b) in enumerate(gates):
            if mutate_last and idx == last:
                op = "XNOR" if op == "XOR" else "XOR"
            va, vb = env[a], env[b]
            if op == "AND":
                env[out] = va & vb
            elif op == "XOR":
                env[out] = va ^ vb
            else:
                env[out] = (va ^ vb) ^ mask
        out_bits = [env[f"y{i+1}"] for i in range(n_out)]
        for w in range(n_out_words):
            for b in range(32):
                exp = 0
                for k in range(nvec):
                    if (exps[k][w] >> b) & 1:
                        exp |= 1 << k
                if out_bits[w * 32 + b] != exp:
                    return False, out_bits
        return True, out_bits

    ok, out_bits = eval_circuit(False)
    assert ok, f"Functional mismatch in {entry['name']}"
    bad_ok, _ = eval_circuit(True)
    assert not bad_ok, f"Last-gate mutation control did not fail in {entry['name']}"
    print(
        f"  [PASS] {entry['name']:38s} | {len(gates):7d}g | {cnt['AND']:6d}A | "
        f"{cnt['XOR']:6d}X | {cnt['XNOR']:4d}XN | GD={max_gd:4d} | AD={max_ad:4d} | "
        f"0 NOT | 0 dead | {nvec}/{nvec} + neg-ctrl OK"
    )
    return out_bits


def main():
    check_reference_kats()
    print("[KAT PASS] Bernstein Salsa20 spec QR/Doubleround + Salsa20/20, Salsa20/12, HSalsa20 KATs OK")
    root = os.path.dirname(os.path.abspath(__file__))
    idx = json.load(open(os.path.join(root, "circuits/index.json")))
    variant_outputs = {}
    for entry in idx:
        out_bits = check_circuit(entry, root, nvec=256)
        v = entry["variant"]
        if v in variant_outputs:
            assert variant_outputs[v] == out_bits, f"Cross-mode output mismatch in variant {v}"
        else:
            variant_outputs[v] = out_bits
    print(f"\nALL {len(idx)} SALSA20 BOOLEAN CIRCUITS VERIFIED 100% EXACT (0 NOT, 0 dead gates).")


if __name__ == "__main__":
    main()
