# Feed-Forward Sponge Variants — Collision Cryptanalysis Note

**Document:** SHA-X-CORE-FF-CRYPT-001  
**Version:** 0.1-draft  
**Status:** Research note; not a SHA-X specification

## 1. Scope

This note records a recent cryptanalysis result relevant to the proposed use of SPONGE-DM or SPONGE-EDM in SHA-X. It is not an attack on SHA-X: the SHA-X permutation P_X is not yet defined.

## 2. The distinction between generic bounds and concrete attacks

A peer-reviewed CRYPTO 2026 paper, *Permutation-Based Hashing with Stronger (Second) Preimage Resistance*, gives improved generic preimage and second-preimage bounds for feed-forward sponge modes. For SPONGE-DM, the paper states:

\[
S_{\mathrm{coll}}=\min(n/2,c/2),\qquad
S_{\mathrm{pre}}=n,\qquad
S_{\mathrm{2pre}}=\min(n,c-\log_2(a)),
\]

where \(a\) is the maximum first-preimage length in blocks.

The collision bound remains the classical sponge generic bound. The improvement is primarily in preimage and second-preimage resistance. It must not be described as a general improvement to collision resistance. [CRYPTO 2026 paper record](https://cris.maastrichtuniversity.nl/en/publications/permutation-based-hashing-with-stronger-second-preimage-resistanc/).

## 3. November 23, 2026 preprint

Ruixi Lv, Guozhen Liu, Shun Li and Siwei Sun submitted *Differential Collision Resistance of Feed-Forward Sponge Variants* to the IACR Cryptology ePrint Archive on **November 23, 2026**, as Paper 2026/2998.

The authors study differential collision attacks on feed-forward sponge variants, including SPONGE-DM and SPONGE-EDM families. They instantiate reduced-round Keccak-p variants configured to match generic collision-strength levels of SHA3-224, SHA3-256, SHA3-384 and SHA3-512, and report classical and quantum attacks that reach more rounds or lower complexity than the compared attacks on the corresponding SHA-3 instances in several cases.

The result is explicitly about the reduced-round instantiations considered. It does **not** claim to break full-round SHA-3. The record classifies the work under attacks and cryptanalysis and lists its submission date; this note treats it as a preprint, not as a peer-reviewed result. [Open Cryptology record](https://opencryptology.org/2026/2998) · [IACR ePrint 2026/2998](https://eprint.iacr.org/2026/2998).

## 4. Implications for SHA-X

1. Generic SPONGE-DM preimage and second-preimage bounds do not prove stronger collision resistance.
2. The feed-forward operation, rate/capacity ratio, squeezing phase and differential propagation through the chosen permutation must be analyzed together.
3. Reduced-round Keccak-p attacks do not transfer automatically to SHA-X, and they do not establish a break of the full-round SHA-3 standard.
4. They do demonstrate that generic security bounds alone are insufficient to approve a new feed-forward mode.
5. No SPONGE-DM or SPONGE-EDM mode should be adopted in SHA-X until the exact equations, padding, domain separation, output procedure, message-length restrictions and security proof assumptions have been reviewed.

## 5. SHA-X research gate

Before choosing a feed-forward mode, the research plan must include:

- a precise specification of the absorption and feed-forward equations;
- explicit limits on message length where required by the proof;
- differential collision analysis for the complete candidate P_X;
- reduced-round and full-round trail searches;
- analysis of the selected rate/capacity ratio and squeeze phase;
- independent cryptanalysis and review.

Until these checks exist, SPONGE-DM and SPONGE-EDM remain research options only.

---
**Conclusion:** feed-forward modes may improve generic preimage and second-preimage bounds, but collision security requires separate concrete cryptanalysis. This is an open research issue, not an approved SHA-X design decision.
