# SHA-X Sponge Security and Parameter Options

**Document:** SHA-X-CORE-SEC-001  
**Version:** 0.1-draft  
**Status:** Research decision note — no mode or parameter profile approved

> This note distinguishes digest length from generic security strength. The bounds below concern an ideal-permutation model and do not establish the security of any concrete SHA-X permutation.

## 1. Why this decision comes before freezing P_X

The project target is a 1024-bit digest. That does **not** imply 1024-bit collision resistance.

For any hash with a 1024-bit output, the generic birthday ceiling for collision resistance is 512 bits. Raising sponge capacity cannot raise that ceiling while the output remains 1024 bits. Achieving a generic collision target of 1024 bits would require at least a 2048-bit digest, as well as a suitable construction.

The other two properties are distinct:

- **Preimage resistance:** given a target digest, find any input that produces it.
- **Second-preimage resistance:** given a particular input, find a different input with the same digest.

The sponge rate/capacity split affects these bounds and must be selected deliberately.

## 2. Generic bounds for the classical sponge

Let:

- \(b\) be the permutation state width;
- \(r\) be the sponge rate;
- \(c\) be the sponge capacity, with \(b=r+c\);
- \(n\) be the digest length.

A 2026 CRYPTO paper by Sun, Li, Zhang, Lefevre, Mennink, Qin and Feng gives tight generic bounds for the classical sponge in the ideal-permutation model:

\[
\begin{aligned}
S_{\mathrm{coll}} &= \min(n/2,c/2),\\
S_{\mathrm{2pre}} &= \min(n,c/2),\\
S_{\mathrm{pre}} &= \min(n,\max(n-r,c/2)).
\end{aligned}
\]

The authors note that the generic attacks matching the preimage and second-preimage bounds use the inverse of the permutation. Since a SHA-X permutation would be public and bijective, its inverse would also be part of the public algorithmic design; these bounds must not be ignored. [Paper record and abstract](https://cris.maastrichtuniversity.nl/en/publications/permutation-based-hashing-with-stronger-second-preimage-resistanc/).

These are generic construction bounds under the paper's model, not predictions that a concrete P_X achieves them. Structural cryptanalysis of P_X can produce lower security.

## 3. Parameter comparison for a 1024-bit digest

The following table evaluates the bounds above for possible classical-sponge profiles.

| Profile | State \(b\) | Rate \(r\) | Capacity \(c\) | Digest \(n\) | Collision | Second preimage | Preimage |
|---|---:|---:|---:|---:|---:|---:|---:|
| A — current candidate | 2048 | 1024 | 1024 | 1024 | 512 | 512 | 512 |
| B — larger capacity | 3072 | 1024 | 2048 | 1024 | 512 | 1024 | 1024 |
| C — smaller rate | 2560 | 512 | 2048 | 1024 | 512 | 1024 | 1024 |

All security columns are in bits.

### Profile A — 2048-bit state

This is the current candidate: one 1024-bit message block is absorbed per permutation call, with \(r=c=1024\).

Its idealized generic bounds are 512 bits for collision, second-preimage and preimage resistance. This is already far beyond typical practical security needs, but it does **not** provide a 1024-bit preimage-security level.

### Profile B — 3072-bit state

Keeping the 1024-bit rate and increasing the capacity to 2048 bits preserves the current 1024-bit absorption width.

Under the generic bounds, this gives 512-bit collision resistance and up to 1024-bit second-preimage and preimage resistance. The cost is a 50% wider permutation state than Profile A (3072 rather than 2048 bits), which is likely to affect permutation implementation cost and performance. Actual performance must be measured; the percentage is a state-width comparison, not a throughput prediction.

### Profile C — 2560-bit state

A 512-bit rate and 2048-bit capacity also meet the same generic bounds as Profile B.

A 1024-bit external message chunk would now require two 512-bit absorption blocks and therefore two permutation calls. This preserves the external chunking convention only as an API/framing choice; the internal sponge rate would be 512 bits.

## 4. A different mode worth investigating: SPONGE-DM

The same CRYPTO 2026 paper studies **SPONGE-DM**, which replaces the ordinary sponge absorption step with a Davies–Meyer-style feed-forward mode.

The paper's abstract reports the following generic bounds for SPONGE-DM:

\[
\begin{aligned}
S_{\mathrm{coll}} &= \min(n/2,c/2),\\
S_{\mathrm{pre}} &= n,\\
S_{\mathrm{2pre}} &= \min(n,c-\log_2(\alpha)),
\end{aligned}
\]

where \(\alpha\) is the maximum size of the first preimage in blocks.

For the current candidate values \(n=r=c=1024\), the abstract therefore suggests:
- 512-bit collision resistance;
- 1024-bit preimage resistance;
- second-preimage resistance of \(\min(1024,1024-\log_2\alpha)\) bits.

For example, if a rigorously defined maximum first-preimage length is \(2^{64}\) blocks, the stated bound becomes 960 bits; for \(2^{128}\) blocks, it becomes 896 bits. The message-length limit is therefore a security parameter, not merely an API detail.

This mode could potentially retain the 2048-bit state while improving preimage resistance. **Do not implement it from the abstract alone.** The exact absorption equations, padding interaction, domain separation, output procedure, assumptions and proof details must be read and independently reviewed before any SHA-X adaptation. The public paper record identifies it as a peer-reviewed CRYPTO 2026 proceedings article, pages 131–162. [CRYPTO 2026 publication record](https://cris.maastrichtuniversity.nl/en/publications/permutation-based-hashing-with-stronger-second-preimage-resistanc/) · [IACR ePrint 2025/963](https://eprint.iacr.org/2025/963).

The paper also introduces a family called SPONGE-EDM with a variable feed-forward width. It is another possible research direction, but adds a parameter that would need to be justified and analyzed.

## 5. What this means for SHA-X

The current 2048-bit P_X-1 and P_X-2 candidates were designed around a 32-word state. If Profile B is selected, the state becomes 48 words and both candidate diffusion networks must be redesigned and re-evaluated. The current candidate results cannot be transferred to a 3072-bit state.

SPONGE-DM, by contrast, may allow the 2048-bit permutation candidate to remain relevant, but it changes the hash mode rather than just its state width. Its absorption and finalization rules must be specified separately.

These choices are not interchangeable:

- **Keep Profile A:** simplest continuation of the current architecture; generic preimage and second-preimage bounds are 512 bits.
- **Choose Profile B:** conventional sponge with up to 1024-bit preimage and second-preimage bounds, while retaining a 1024-bit rate; requires redesigning P_X for 3072 bits.
- **Investigate SPONGE-DM:** potentially retains a 2048-bit state and raises preimage strength; exact proof assumptions and the message-length bound must be reviewed first.

## 6. Research recommendation

Do not freeze the state width or finalize the permutation yet.

The most efficient next research step is to examine the full SPONGE-DM and SPONGE-EDM definitions and proof, then compare them with the classical-sponge profiles. This could avoid redesigning P_X for a 3072-bit state while still meeting a stronger preimage target.

For the project target, the honest generic expectation for a 1024-bit digest is:
- at most 512-bit collision resistance;
- a selectable preimage/second-preimage target, depending on the mode and parameters.

Only after the mode and desired security targets are explicit should the state width, candidate permutation architecture and rate be frozen.

## 7. References

1. S. Sun, S. Li, Z. Zhang, C. Lefevre, B. Mennink, Z. Qin and D. Feng, [Permutation-Based Hashing with Stronger (Second) Preimage Resistance](https://doi.org/10.1007/978-3-032-35412-9_5), CRYPTO 2026, LNCS 16805, pp. 131–162.
2. IACR Cryptology ePrint Archive, [Paper 2025/963](https://eprint.iacr.org/2025/963), updated June 4, 2026.
3. Team Keccak, [Note on Keccak Parameters and Usage](https://keccak.team/files/NoteOnKeccakParametersAndUsage.pdf), discussion of the capacity-based claimed-security ceiling.
4. NIST, [Tight Preimage Resistance of the Sponge Construction](https://csrc.nist.gov/presentations/2022/tight-preimage-resistance-of-the-sponge-constructi), presentation record, May 11, 2022.

---
**Status:** research note only. No SHA-X state width, sponge mode or security target is changed by this document.
