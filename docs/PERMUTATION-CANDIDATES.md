# SHA-X — Permutation Candidate Architectures

**Document:** SHA-X-CORE-PERM-CAND-001  
**Version:** 0.1-draft  
**Status:** Research candidates — not normative, not security-reviewed  
**Parent research:** [Permutation Design Study](./PERMUTATION-DESIGN.md)

> This document defines two concrete *architectural templates* for experiments. It does not define a finalized permutation: rotation schedules, round constants and round count remain open. Neither candidate is approved for use in the SHA-X hash function.

## 1. Design constraints and caveats

The current project envelope is:

- 64-bit machine words;
- a candidate state of 32 words, or 2048 bits;
- a target digest of 1024 bits;
- a 1024-bit input block.

The 2048-bit state and sponge profile remain candidates, not frozen algorithm requirements. This document assumes a 32-word state only to make the two experiments comparable.

A 1024-bit digest does not imply 1024-bit collision resistance. For a Keccak-style sponge security claim, the capacity is the controlling generic bound: the Keccak team describes a claimed strength of about 2^(c/2), unless a generic attack is cheaper. If the proposed capacity is 1024 bits, that gives a conservative generic security level of about 512 bits. This says nothing about the security of a yet-undefined permutation. [Keccak security rationale](https://keccak.team/keccak_strengths.html)

The standardized Keccak-f family uses widths 25, 50, 100, 200, 400, 800 and 1600 bits; 2048 bits is not one of those standardized instances. Ascon is a separate standardized SPN permutation with a 320-bit state of five 64-bit words. Their design principles are useful references, but their published security analyses cannot be transferred to a new 2048-bit design. [Keccak specification summary](https://keccak.team/keccak_specs_summary.html) · [NIST SP 800-232](https://csrc.nist.gov/pubs/sp/800/232/final)

For formulas below, the research-only convention is:
- state words are `A[0] ... A[31]`;
- each word is an unsigned 64-bit integer;
- bit 0 is the least significant bit;
- `ROTL(x,n)` means a 64-bit cyclic left rotation;
- `+` means addition modulo 2^64;
- word index operations are ordinary integer operations, not byte serialization.

These conventions must be reconciled with the main specification before implementation becomes normative.

## 2. Candidate P_X-1 — SPN with a 4-bit substitution layer

### 2.1 State and substitution

Let

\[
A=(A_0,A_1,\ldots,A_{31}),\qquad A_i\in\mathbb{Z}/2^{64}\mathbb{Z}.
\]

Each 64-bit word contains 16 nibbles. Apply the same 4-bit bijection independently to all 512 nibbles in the state.

The initial experiment may use the PRESENT 4-bit S-box:

| x | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S(x) | C | 5 | 6 | B | 9 | 0 | A | D | 3 | E | F | 8 | 4 | 7 | 1 | 2 |

It is a permutation, so the substitution layer is invertible. The PRESENT design paper reports a maximum differential count of 4 for nonzero input/output differences and a maximum absolute Walsh coefficient of 8 for its S-box. Those are useful component-level properties, not a security result for SHA-X. The paper's active-S-box bounds depend on PRESENT's own specific diffusion wiring; **they do not apply to the diffusion network below**. [Bogdanov et al., PRESENT (CHES 2007)](https://www.iacr.org/archive/ches2007/47270450/47270450.pdf)

The component metrics can be reproduced with the dependency-free checker [`research/sbox_metrics.py`](../research/sbox_metrics.py):

```bash
python3 research/sbox_metrics.py
```

The checker verifies bijectivity, the inverse table, the maximum nonzero-input DDT entry and the maximum absolute nontrivial Walsh coefficient. It analyzes the S-box only.

### 2.2 Reversible word-diffusion network

For every stage k = 0, 1, 2, 3, 4, pair each word index i whose k-th index bit is zero with:

\[
j=i\oplus 2^k.
\]

For each disjoint pair (i,j), using stage- and pair-specific rotation offsets a and b, perform the following two assignments in order:

\[
\begin{aligned}
x' &= x\oplus \operatorname{ROTL}(y,a),\\
y' &= y\oplus \operatorname{ROTL}(x',b),
\end{aligned}
\]

where x and y are the old pair values and the second equation deliberately uses the updated x'.

This pair transformation is invertible. Given x' and y', recover:

\[
\begin{aligned}
y &= y'\oplus \operatorname{ROTL}(x',b),\\
x &= x'\oplus \operatorname{ROTL}(y,a).
\end{aligned}
\]

Each stage is a parallel set of disjoint reversible pair transformations. The five pairings connect the 32 word positions along the five dimensions of a 5-dimensional hypercube. This establishes a connected word-interaction graph; it does **not** prove rapid bit-level diffusion, a high branch number, or resistance to differential trails.

**Preliminary probes:** a deterministic test-only schedule (seed `0x53484158`) was evaluated on all 2048 one-bit input differences. The output Hamming weights had minimum 32, median 85, mean 90.969 and maximum 193; each output activated 31–32 of the 32 words. The same layer was also tested for all 7,680 nonzero values in each of the 512 possible single-active-nibble positions: output activity ranged from 32 to 224 nibbles, with median 106 and mean 110.190. Thus the minimum input-plus-output active-nibble sum in this restricted single-active-nibble test set was 33. The inverse restored 100/100 deterministic random states. The experiment is reproducible with [`research/p_x1_linear_diffusion.py`](../research/p_x1_linear_diffusion.py). These are single-input diagnostics for one arbitrary schedule, not a branch-number proof, not a multi-round trail analysis and not evidence of cryptographic security; multi-active-nibble inputs may produce lower activity sums.

### 2.3 Round definition

Let RC[r,i] be a public 64-bit round constant and let a[r,k,i], b[r,k,i] be public rotation offsets in the range 1..63. Their derivation and values are open.

Define:
- C_r: XOR RC[r,i] into each word A[i];
- S: apply the 4-bit S-box to every nibble;
- M[r,k]: apply the reversible pair network for stage k;
- L_r = M[r,4] ◦ M[r,3] ◦ ... ◦ M[r,0].

The experimental round is:

\[
R_r=L_r\circ S\circ C_r.
\]

The N-round candidate is:

\[
P_{X-1}=R_{N-1}\circ\cdots\circ R_1\circ R_0.
\]

Because constant XOR, S-box substitution and every pair shear are bijective, each round and the full composition are bijective for every fixed choice of parameters. The inverse can be implemented by applying the inverse stages in reverse order and using the inverse S-box.

**What remains unproven:** security of the complete permutation, adequate active-S-box growth, resistance to linear/differential/integral/algebraic attacks, and an appropriate number of rounds.

## 3. Candidate P_X-2 — ARX-Feistel with hypercube pairings

This candidate uses only 64-bit addition, XOR, rotations and word swaps.

For each stage k = 0, 1, 2, 3, 4, use the same disjoint pairing rule:

\[
j=i\oplus 2^k,\qquad i_k=0.
\]

For a pair (i,j), let x = A[i] and y = A[j]. Define a branch function:

\[
F_{r,k,i}(y)=
\left(\operatorname{ROTL}(y,a)+\operatorname{ROTL}(y,b)\right)
\oplus \operatorname{ROTL}(y,c)\oplus K_{r,k,i},
\]

where the addition is modulo 2^64. The offsets a, b and c and the constant K[r,k,i] are fixed public parameters; their values and derivation remain open.

Apply the Feistel update:

\[
\begin{aligned}
x' &= y,\\
y' &= x+F_{r,k,i}(y)\pmod{2^{64}}.
\end{aligned}
\]

The inverse is immediate:

\[
\begin{aligned}
y &= x',\\
x &= y'-F_{r,k,i}(x')\pmod{2^{64}}.
\end{aligned}
\]

Define one macro-round as the composition of all five stages, in increasing k order. A complete candidate permutation applies N macro-rounds:

\[
P_{X-2}=T_{N-1}\circ\cdots\circ T_1\circ T_0.
\]

Each pair update is a Feistel permutation regardless of whether F itself is invertible. Since every stage consists of disjoint pairs, each stage and therefore the full composition is bijective.

**Cryptanalysis warning:** do not estimate a trail's total differential probability by multiplying independent probabilities for consecutive modular additions. Qin and Wu show that constraints and non-uniform intermediate bits can make some such trails impossible or change their probability; they develop SAT-based validation and #SAT-based probability calculation for these cases ([Qin & Wu, 2022](https://arxiv.org/abs/2203.09741)). P_X-2 therefore needs a carry-aware model that validates the complete trail, not just isolated addition transitions.

**What remains unproven:** strength of the ARX branch function, differential and rotational resistance, diffusion speed, resistance to structural attacks, and the required macro-round count. ARX is not automatically secure because it uses addition, rotation and XOR; the literature provides dedicated differential and rotational cryptanalysis methods for such designs. [Leurent, Analysis of Differential Attacks in ARX Constructions](https://doi.org/10.1007/978-3-642-34961-4_15) · [Khovratovich and Nikolić, Rotational Cryptanalysis of ARX](https://orbilu.uni.lu/handle/10993/20041)

## 4. Comparison

| Property | P_X-1: SPN | P_X-2: ARX-Feistel |
|---|---|---|
| Nonlinear mechanism | 4-bit S-boxes | Carries from modular additions |
| Bijectivity | Invertible S-box and reversible XOR/rotation shears | Feistel construction |
| Main analysis tools | DDT/LAT, active S-box bounds, MILP/SAT, integral analysis | Modular-addition differential models, rotational analysis, MILP/SAT |
| Implementation profile | Nibble S-box; bit-sliced implementation should be evaluated | Native 64-bit arithmetic and rotations |
| Main open risk | Custom diffusion may permit low-weight trails | ARX branch function may have exploitable differential/rotational structure |
| Current status | Research template only | Research template only |

The candidates are not ranked by security. Their purpose is to make different design trade-offs testable under one fixed state layout.

## 5. Experimental protocol

### Gate A — Mathematical correctness
1. Implement the forward and inverse form of every layer independently.
2. Exhaustively verify the 4-bit S-box permutation and its inverse.
3. Check that each pair operation followed by its inverse restores all 128 pair bits.
4. Check every complete round and reduced-round permutation against its inverse using deterministic random states and boundary patterns.
5. Publish intermediate-state test vectors.

### Gate B — Diffusion diagnostics
1. Flip each of the 2048 input bits individually in a controlled set of input states.
2. Record output Hamming distances after each layer, each round and each reduced-round count.
3. Build bit- and word-dependency matrices.
4. Measure the time-to-spread and identify persistent low-diffusion patterns.
5. Repeat with many reproducible seeds and publish the raw data.

Avalanche and statistical tests are diagnostics, not cryptographic proofs.

### Gate C — Cryptanalysis
For P_X-1:
- compute exact difference distribution and linear approximation tables for the S-box;
- search for low-weight differential and linear trails across the proposed diffusion layer;
- derive active-S-box lower bounds for this layer instead of borrowing PRESENT's theorem;
- analyze integral properties, algebraic degree growth, invariant subspaces and fixed points.

For P_X-2:
- model addition differentials with carry constraints;
- search for differential and rotational trails;
- inspect rotational symmetries and slide-like structures;
- evaluate algebraic degree growth, integral properties, fixed points and short cycles.

For both:
- analyze many reduced-round variants;
- document the best known attack and the remaining margin;
- obtain independent cryptanalysis before any security claim.

### Gate D — Engineering
- Build a simple reference implementation first.
- Add a separate optimized implementation only after the reference passes.
- Differential-test the two implementations.
- Fuzz the API and test empty, partial, exact-block and multi-block messages after the sponge mode is defined.
- Benchmark x86-64 and AArch64 only after the same correctness vectors pass.

## 6. Recommended order

1. Prototype P_X-1 first. The S-box has published component metrics and can be exhaustively characterized; this gives the analysis effort a concrete starting point.
2. Prototype P_X-2 as a competing baseline, not as a presumed faster or weaker design.
3. Compare the candidates using the same test corpus and analysis tools.
4. Reject either candidate if it exhibits structural weaknesses, even if it is fast or has a visually convincing avalanche score.
5. Do not select N, round constants or rotation offsets by intuition alone. Parameter selection must be backed by documented search and cryptanalytic results.
6. Once a candidate has a complete parameter set, publish a draft specification and request external review before modifying the normative SHA-X specification.

## 7. Mode and output remain separate decisions

These candidates define only a possible 2048-bit permutation. They do not finalize:
- sponge absorption and the exact rate/capacity split;
- message padding and domain separation;
- finalization and output extraction;
- byte order or digest serialization;
- the normative digest function API.

In particular, “return the first 16 words” is not an approved output rule. The 1024-bit output must be specified as part of the mode, including its framing and finalization procedure.

## 8. References

1. Team Keccak, [Keccak specifications summary](https://keccak.team/keccak_specs_summary.html).
2. Team Keccak, [Strengths of Keccak](https://keccak.team/keccak_strengths.html).
3. NIST, [SP 800-232 — Ascon-Based Lightweight Cryptography](https://csrc.nist.gov/pubs/sp/800/232/final), August 2025.
4. A. Bogdanov et al., [PRESENT: An Ultra-Lightweight Block Cipher](https://www.iacr.org/archive/ches2007/47270450/47270450.pdf), CHES 2007.
5. G. Leurent, [Analysis of Differential Attacks in ARX Constructions](https://doi.org/10.1007/978-3-642-34961-4_15), ASIACRYPT 2012.
6. D. Khovratovich and I. Nikolić, [Rotational Cryptanalysis of ARX](https://orbilu.uni.lu/handle/10993/20041), FSE 2010.
7. H. Qin and B. Wu, [Towards non-independence of modular additions in searching differential trails of ARX ciphers](https://arxiv.org/abs/2203.09741), 2022.

---
**Research status:** two bijective architecture templates are defined. No final parameter set, round count, SHA-X digest construction or cryptographic security claim has been approved.
