# SHA-X Permutation Design Study

**Document:** SHA-X-CORE-PERM-001  
**Version:** 0.1-draft  
**Status:** Research study — no construction selected  
**Scope:** Candidate permutation architectures for the 2048-bit state under consideration.

> This document is an engineering and cryptographic research note. It is not a normative SHA-X specification, a security proof, or evidence that any proposed design is secure.

## 1. Current design envelope

The following values are project requirements or current candidates; they must not be conflated.

| Property | Value | Status |
|---|---:|---|
| Digest length | 1024 bits (128 bytes) | Project target |
| Machine word | 64 bits | Selected |
| Input block | 1024 bits (128 bytes) | Selected |
| State width | 2048 bits (32 × 64-bit words) | Candidate |
| Sponge rate | 1024 bits | Candidate |
| Sponge capacity | 1024 bits | Candidate |
| Permutation | P_X | Undefined |
| Round count | — | Open |
| Padding and domain separation | — | Open |

For the classical sponge, a peer-reviewed CRYPTO 2026 paper gives tight generic bounds in the ideal-permutation model: collision resistance of min(n/2,c/2), second-preimage resistance of min(n,c/2), and preimage resistance of min(n,max(n-r,c/2)) bits. For the current candidate n = r = c = 1024, each bound is 512 bits. These are construction-level bounds, not claims about a concrete P_X; structural weaknesses, distinguishers, differential trails, or implementation defects can reduce security substantially. See [Sponge Security and Parameter Options](./SPONGE-SECURITY-OPTIONS.md) for the parameter comparison and an alternative mode under study.

The rate/capacity split and output procedure must be specified together. A 1024-bit digest cannot be defined merely by saying “take the first 16 words” unless the exact state layout, squeeze procedure, domain separation and serialization are fixed.

## 2. Requirements for P_X

If SHA-X uses a sponge construction, P_X must be a permutation over the complete state:

\[
P_X : \{0,1\}^{2048} \rightarrow \{0,1\}^{2048}.
\]

It must satisfy:

1. **Bijectivity:** every output state has exactly one input state.
2. **Nonlinearity:** the round function must resist useful linear and differential approximations.
3. **Diffusion:** a small input difference should spread across the state quickly.
4. **No structural symmetries:** avoid simple rotational, slide, invariant-subspace or fixed-point structures.
5. **Round constants:** constants should break symmetries and be reproducible from a transparent derivation.
6. **Explicit specification:** every index, bit order, rotation, constant and arithmetic operation must be exact.
7. **Implementation independence:** a reference implementation and test vectors must be reproducible by a separate implementation.
8. **Analysis margin:** the final round count must be chosen only after cryptanalysis of reduced-round variants and a documented safety margin.

A permutation being bijective is necessary for this sponge design, but it is not sufficient for cryptographic security.

## 3. Candidate architecture families

### 3.1 SPN-style permutation

An SPN (substitution-permutation network) alternates nonlinear substitutions with linear diffusion.

Typical round outline:

\[
A \leftarrow A \oplus RC_i, \qquad
A \leftarrow S(A), \qquad
A \leftarrow L(A).
\]

**Advantages**
- Clear separation between nonlinearity and diffusion.
- Differential and linear analysis can use established tools and metrics.
- Strong diffusion can be designed and measured independently.

**Risks**
- A 64-bit S-box is not automatically a good choice; its differential uniformity, linear properties, algebraic degree and implementation cost all matter.
- Small S-boxes require careful bit-sliced layout and a diffusion layer with strong branch properties.
- A weak or poorly justified S-box can undermine the whole construction.

**Assessment:** plausible research direction, but requires a fully specified S-box strategy and measurable diffusion bounds.

### 3.2 ARX-style permutation

ARX combines addition modulo 2^64, bitwise XOR and fixed rotations.

\[
x \boxplus y = (x+y) \bmod 2^{64}.
\]

**Advantages**
- Maps naturally to 64-bit processors.
- No lookup tables are required.
- Rotations and XORs are straightforward to implement and test.

**Risks**
- Modular addition is nonlinear over bits but does not automatically provide strong diffusion.
- The placement and dependency graph of additions are critical.
- Rotational and differential properties must be studied, not guessed.
- Every state update must preserve invertibility; an arbitrary sequence of additions is not automatically a permutation.

**Assessment:** attractive for a 64-bit implementation, but the word schedule and reversible state update structure need a rigorous rationale.

### 3.3 Feistel-style permutation

A Feistel network splits the state into two halves and applies a round function while swapping/mixing the halves.

A generic Feistel round can be bijective even when its round function is not invertible.

**Advantages**
- Bijectivity is relatively easy to establish.
- Round functions can be iterated and independently tested.
- A large state can be divided into structured branches.

**Risks**
- Diffusion may be slower than a well-designed SPN.
- The round function still needs strong nonlinear and differential properties.
- Branch count, branch width and round schedule materially affect security.

**Assessment:** useful as a reference candidate where a simple bijectivity argument is valuable; no security conclusion follows from Feistel structure alone.

## 4. Comparison matrix

| Criterion | SPN | ARX | Feistel |
|---|---|---|---|
| Bijectivity argument | Depends on invertible layers | Depends on reversible update schedule | Straightforward for standard Feistel |
| Nonlinearity source | S-box / nonlinear layer | Modular addition | Round function |
| Diffusion design | Linear layer and branch metrics | Word dependency graph | Cross-branch mixing |
| 64-bit implementation | Good with bit-slicing | Naturally suited | Depends on round function |
| Main analysis focus | Differential/linear trails, S-box metrics | Differential/rotational analysis | Differential trails and round function |
| Main design risk | Weak S-box or diffusion | Weak mixing schedule | Insufficient rounds or slow diffusion |

No row in this table should be read as a security ranking. A well-designed construction in any family can be stronger than a poorly designed construction in another.

## 5. Reference points from published designs

These are research references, not templates to copy blindly:

- **Keccak / SHA-3:** a standardized sponge construction using a 1600-bit permutation with 64-bit lanes. Its specification and public design rationale are useful examples of exact state mapping, round structure and capacity reasoning.
- **Ascon:** a permutation with round-constant, substitution and linear layers; useful as an example of explicitly separating nonlinearity and diffusion.
- **Eaglesong:** a published sponge-based ARX hash that studies how ARX operations can be combined with strong diffusion. It is a useful research comparison, not a drop-in design for SHA-X.

SHA-X must not claim novelty or security merely by changing the state width, number of words, rotation constants or round count of an existing design.

## 6. Required evaluation before selecting P_X

### 6.1 Mathematical checks
- Prove each round is bijective, or prove the composition is bijective.
- Define the inverse round for test purposes.
- Confirm all constants are fixed and generated transparently.
- Identify invariant subspaces, symmetries and degenerate states.

### 6.2 Diffusion and statistical experiments
- Measure bitwise avalanche across every input bit and representative states.
- Measure propagation after each round, not only after the full permutation.
- Record bit and word dependency matrices.
- Test output bit balance and correlations over large reproducible sample sets.
- Treat statistical tests as diagnostics only; passing them is not proof of cryptographic security.

### 6.3 Cryptanalytic work
- Differential and linear trail searches.
- Rotational analysis for ARX candidates.
- Algebraic degree growth and algebraic structure checks.
- Reduced-round distinguishers and attacks.
- Search for fixed points, short cycles and invariant structures.
- Compare attacks against the full round count and document the security margin.

### 6.4 Engineering validation
- Independent reference implementation.
- Intermediate-state known-answer vectors for each round.
- Cross-implementation differential tests.
- Fuzzing and property tests.
- Benchmarks on at least x86-64 and AArch64 before performance claims.

## 7. Proposed research workflow

1. Keep the current Rust primitives unchanged; they are generic building blocks, not a cryptographic permutation.
2. Write small, independently executable prototypes for at least two candidate families.
3. Prove bijectivity on paper before measuring speed.
4. Build automated avalanche, dependency and reduced-round analysis harnesses.
5. Reject candidates with unexplained symmetries or weak diffusion.
6. Select a candidate only after documenting the evidence and remaining uncertainty.
7. Update the normative SHA-X specification before implementing the selected permutation in the production core.

## 8. Current recommendation

Do **not** freeze a permutation yet.

For the next research iteration, compare:
- a 32 × 64-bit SPN candidate with a clearly specified invertible nonlinear layer and diffusion layer; and
- a 32 × 64-bit ARX candidate with an explicitly reversible word-update schedule.

Use a Feistel construction as a control candidate if it helps isolate the effect of the round function from the state-mixing strategy.

The selection criteria should be: a clear bijectivity argument, strong measured diffusion, no obvious structural weakness, a documented cryptanalytic margin, and an independently reproducible implementation. Performance is important, but it comes after the security rationale.

## 9. References

1. NIST, **FIPS 202 — SHA-3 Standard: Permutation-Based Hash and Extendable-Output Functions**: https://csrc.nist.gov/pubs/fips/202/final
2. Keccak Team, **Keccak specifications summary**: https://keccak.team/keccak_specs_summary.html
3. Keccak Team, **Strengths of Keccak**: https://keccak.team/keccak_strengths.html
4. Ascon, **Lightweight Authenticated Encryption and Hashing**: https://doi.org/10.1007/s00145-021-09398-9
5. Szepieniec and Ashur, **Eaglesong: an ARX hash with fast diffusion**: https://research.tue.nl/en/publications/eaglesong-an-arx-hash-with-fast-diffusion/

---
**Status reminder:** SHA-X has no finalized P_X, no approved round count and no security claim at this stage.
