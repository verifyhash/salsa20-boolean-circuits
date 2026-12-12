# Salsa20 Boolean Circuits: Salsa20/20 (61,097 Gates, 10,392 ANDs, AD=384), Salsa20/12 & HSalsa20

Fourteen verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR, XNOR}` (**zero `NOT` gates, zero dead gates**) implementing the **Salsa20** stream cipher family (Daniel J. Bernstein, eSTREAM Portfolio Profile 1 & NaCl/XSalsa20):

- **Salsa20/20-Block384 (`384 -> 512`):** 20-round block function with 256-bit key + 64-bit nonce + 64-bit block counter and the 128-bit diagonal constant `"expand 32-byte k"` algebraically folded — from **`61,097` gates (`10,392` ANDs)** down to **`AD = 384` (`GD = 848`)**.
- **Salsa20/20-State512 (`512 -> 512`):** General 16-word 20-round core strictly over **`{AND, XOR}` (`0` XNOR, `0` NOT)** — from **`61,984` gates (`10,416` ANDs)** down to **`AD = 385` (`GD = 850`)**.
- **Salsa20/12-Block384 (`384 -> 512`):** Official eSTREAM Portfolio Profile 1 12-round block function — from **`37,289` gates (`6,424` ANDs)** down to **`AD = 232` (`GD = 512`)**.
- **HSalsa20-Block384 (`384 -> 256`):** 20-round NaCl / libsodium XSalsa20 subkey-derivation core (no feedforward) — from **`58,905` gates (`9,904` ANDs, only `1` XNOR)** down to **`AD = 379` (`GD = 840`)**.

## Complete Circuit Table (`0` NOT, `0` dead gates)

All metrics below are generated directly from `circuits/index.json`:

| Circuit | I/O Bits | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Notes |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| *Exact ripple decomposition (Salsa20/20 general state)* | `512 -> 512` | — | **10,416** | — | — | — | — | — | Exact `336 × 31` ANDs for 320 round + 16 feedforward 32-bit additions |
| **`salsa20_20_block384_min_gate`** | `384 -> 512` | **61,097** | **10,392** | 50,648 | 57 | **0** | **5,017** | **1,650** | Smallest gate & AND count in this release (`-24` ANDs vs `336 × 31 = 10,416` via triple `"expand 32-byte k"` folding) |
| **`salsa20_20_block384_balanced_bk`** | `384 -> 512` | **83,150** | **34,751** | 48,228 | 171 | **0** | **1,374** | **628** | Brent-Kung prefix adders + Round-0 polarity normalization (`3.65x` lower GD, `2.63x` lower AD vs `min_gate`) |
| **`salsa20_20_block384_shifted_sklansky`** | `384 -> 512` | **110,143** | **52,773** | 57,196 | 174 | **0** | **970** | **405** | Offset-1 Shifted-Sklansky prefix adders (`5.00 AD/add`, matches uniform degree bound `ceil(log2(32)) = 5`) |
| **`salsa20_20_block384_min_ad`** | `384 -> 512` | **177,994** | **98,898** | 78,912 | 184 | **0** | **848** | **384** | Lowest AND-depth in this release (`4.74 AD/add` via arrival-time interval-DP prefix, `4.30x` lower AD vs `min_gate`) |
| **`salsa20_20_state512_min_gate`** | `512 -> 512` | **61,984** | **10,416** | 51,568 | 0 | **0** | **5,112** | **1,651** | Pure `{AND, XOR}` general 512-bit state (exact `336 × 31 = 10,416` ANDs, `0` XNOR, `0` NOT) |
| **`salsa20_20_state512_balanced_bk`** | `512 -> 512` | **84,160** | **35,280** | 48,880 | 0 | **0** | **1,378** | **629** | Pure `{AND, XOR}` Brent-Kung general 512-bit state (`0` XNOR, `0` NOT) |
| **`salsa20_20_state512_shifted_sklansky`** | `512 -> 512` | **111,376** | **53,424** | 57,952 | 0 | **0** | **971** | **405** | Pure `{AND, XOR}` offset-1 Shifted-Sklansky (`5.00 AD/add`, `0` XNOR, `0` NOT) |
| **`salsa20_20_state512_min_ad`** | `512 -> 512` | **180,204** | **100,128** | 80,076 | 0 | **0** | **850** | **385** | Pure `{AND, XOR}` arrival-time interval-DP (`4.75 AD/add`, `0` XNOR, `0` NOT) |
| **`salsa20_12_block384_min_gate`** | `384 -> 512` | **37,289** | **6,424** | 30,808 | 57 | **0** | **3,009** | **1,002** | eSTREAM Portfolio Profile 1 (12 rounds), `-24` ANDs vs `208 × 31 = 6,448` via triple sigma folding |
| **`salsa20_12_block384_shifted_sklansky`** | `384 -> 512` | **67,519** | **32,421** | 34,924 | 174 | **0** | **586** | **245** | eSTREAM Salsa20/12 offset-1 Shifted-Sklansky (`49 × 5.00 = 245` AD) |
| **`salsa20_12_block384_min_ad`** | `384 -> 512` | **109,098** | **60,722** | 48,192 | 184 | **0** | **512** | **232** | eSTREAM Salsa20/12 arrival-time interval-DP (`4.73 AD/add`) |
| **`hsalsa20_block384_min_gate`** | `384 -> 256` | **58,905** | **9,904** | 49,000 | 1 | **0** | **4,995** | **1,636** | XSalsa20 / NaCl key-derivation core (20 rounds, no feedforward), `-16` ANDs vs `320 × 31 = 9,920`, `1` XNOR |
| **`hsalsa20_block384_shifted_sklansky`** | `384 -> 256` | **105,758** | **50,438** | 55,254 | 66 | **0** | **960** | **400** | HSalsa20 offset-1 Shifted-Sklansky (`80 × 5.00 = 400` AD) |
| **`hsalsa20_block384_min_ad`** | `384 -> 256` | **170,683** | **94,536** | 76,071 | 76 | **0** | **840** | **379** | HSalsa20 arrival-time interval-DP (`4.74 AD/add`) |

> **Scope and prior-art note:** Neither the NIST Circuit Complexity Project (`usnistgov/Circuits`) nor the University of Bristol MPC-Circuits archive (`Bristol Fashion`) publishes a Salsa20, Salsa20/12, or HSalsa20 Boolean circuit benchmark. Comparisons above are therefore stated strictly against the exact `31`-AND-per-addition ripple decomposition (`336 × 31 = 10,416` for Salsa20/20, `208 × 31 = 6,448` for Salsa20/12, `320 × 31 = 9,920` for HSalsa20) and across the Pareto trade-offs inside this release. No claim of proven global gate-count or depth optimality is made.

## Algebraic Constructions

1. **Triple Constant Folding of `"expand 32-byte k"` (`-24` ANDs in Salsa20/20 & Salsa20/12, `-16` ANDs in HSalsa20):**
   In Salsa20's `4×4` state matrix, the four little-endian sigma constants sit on the main diagonal (`x0 = 0x61707865`, `x5 = 0x3320646e`, `x10 = 0x79622d32`, `x15 = 0x6b206574`, with trailing-zero counts `0, 1, 1, 2`). Because `quarterround(y0, y1, y2, y3)` leaves `y0` unchanged through its first two additions (`y0 + y3` and `z1 + y0`), each diagonal constant participates in **three** constant-plus-variable additions (Round-0 step 1, Round-0 step 2, and final feedforward; two in feedforward-free HSalsa20). Folding a constant with `tz` trailing zeros reduces a 32-bit ripple adder from `31` ANDs to `30 - tz` ANDs (`-1, -2, -2, -3 = -8` ANDs per pass), saving **`24` ANDs** (`10,392` vs `10,416` in Salsa20/20; `6,424` vs `6,448` in Salsa20/12) and **`16` ANDs** (`9,904` vs `9,920` in HSalsa20), plus `863` net linear (`XOR`/`XNOR`) gates (`887` total gates vs `61,984`-gate `State512`) via simplified constant-addition carry steps.
2. **Complete Round-0 Polarity Normalization (`0` NOT):**
   Materializing one constant-`1` wire (`XNOR(k1, k1)`) and normalizing negative polarities after Round 0's constant additions and Step-4 diagonal XOR (`x[i0] ^= ROTL(t, 18)`) keeps downstream Rounds 1–19 purely positive without a single `NOT` gate, preventing polarity-expansion overhead in Brent-Kung, Shifted-Sklansky, and interval-DP prefix trees.
3. **Offset-1 Shifted-Sklansky Prefix Adders (`5.00 AD/addition`):**
   A standard bit-0-aligned 32-bit Sklansky prefix tree splits power-of-2 intervals starting at bit `0`, yielding `AD = 6` on carry `c_31 = G_{30:0}` even though its algebraic degree is `32 = 2^5`. Shifting the Sklansky block boundaries by `+1` (`[0]`, `[1..2]`, `[3..6]`, `[7..14]`, `[15..30]`) aligns each propagate-group degree `2^k` with generate-group degree `2^k` so `G_{2^k - 2 : 0}` completes in exact `AD = k` — achieving `AD = 5` per uniform-arrival 32-bit addition (`81 × 5 = 405` AD for Salsa20/20, `49 × 5 = 245` AD for Salsa20/12, `80 × 5 = 400` AD for HSalsa20).
4. **Arrival-Time-Aware Exact Interval-DP Prefix Compression (`4.74 AD/addition`, `AD = 384`):**
   Across Salsa20's quarterround rotations (`ROTL 7, 9, 13, 18`), early low-order sum bits (`AD = t + 0..4`) rotate into upper bit positions while late high-order bits (`AD = t + 5`) wrap into low positions. For every 32-bit addition, an exact `O(31^3)` interval dynamic program computes `(G_{r:l}, P_{r:l})` split points tailored to the exact per-bit arrival `(AD, GD)` profile with reuse-first tie-breaking, precomputing upper-bit `(G, P)` groups while late wrapped low bits arrive — breaking the uniform-arrival `5.00 AD/addition` barrier down to **`AD = 384` (`4.74 AD/add`, `GD = 848`)** on Salsa20/20-Block384, **`AD = 385` (`GD = 850`)** on pure-`{AND, XOR}` State512, **`AD = 232` (`4.73 AD/add`, `GD = 512`)** on Salsa20/12, and **`AD = 379` (`4.74 AD/add`, `GD = 840`)** on HSalsa20.

## Specification & Bit-Order Convention

- **Diagonal constants (`"expand 32-byte k"`):** `x0 = 0x61707865`, `x5 = 0x3320646e`, `x10 = 0x79622d32`, `x15 = 0x6b206574`.
- **Block384 input wiring (`k1..k256`, `n1..n128`):** Word-by-word LSB-first little-endian 32-bit words; `k[0..3]` occupy state words `1, 2, 3, 4`, `k[4..7]` occupy `11, 12, 13, 14`, and `n[0..3]` (64-bit nonce `||` 64-bit block counter for Salsa20, or 128-bit input for HSalsa20) occupy `6, 7, 8, 9`.
- **State512 input wiring (`x1..x512`):** General 16 little-endian 32-bit state words `x[0..15]`, LSB-first per word.
- **Output wiring (`y1..y512` / `y1..y256`):** `out[0..15]` for Salsa20/20 and Salsa20/12; `[z0, z5, z10, z15, z6, z7, z8, z9]` for HSalsa20.

## Verification & Reproducibility

Every circuit is verified by the bundled zero-dependency Python verifier against Bernstein's specification `quarterround` and `doubleround` KATs, `libsodium`-confirmed Salsa20/20, Salsa20/12, and HSalsa20 KATs, `256` bitsliced vectors (including cross-mode equivalence across all Pareto points), exact gate/depth/dead-gate tallies, filename/index SHA-256 parity, and a last-gate must-fail mutation control:

```bash
sha256sum -c SHA256SUMS
python3 verify_salsa20_circuits.py
```

## References

- **D. J. Bernstein** (2005), *Salsa20 specification*, eSTREAM, ECRYPT Stream Cipher Project, Report 2005/025.
- **D. J. Bernstein** (2008), *The Salsa20 family of stream ciphers*, in *New Stream Cipher Designs: The eSTREAM Finalists*, LNCS 4986, pp. 84–97, Springer.
- **D. J. Bernstein** (2008/2011), *Extending the Salsa20 nonce* (HSalsa20 / XSalsa20).
- **J. Sklansky** (1960), *Conditional-Sum Addition Logic*, IRE Transactions on Electronic Computers, EC-9(2):226–231.
- **R. P. Brent & H. T. Kung** (1982), *A Regular Layout for Parallel Adders*, IEEE Transactions on Computers, C-31(3):260–264.
- **J. Boyar & R. Peralta** (2006), *Concrete Multiplicative Complexity of Symmetric Functions*, MFCS 2006 (IACR ePrint 2005/402).
- **N. P. Smart et al.**, *Bristol Fashion MPC Circuits*; **NIST Circuit Complexity Project** (`usnistgov/Circuits`).

## License

MIT License — see [LICENSE](LICENSE).
