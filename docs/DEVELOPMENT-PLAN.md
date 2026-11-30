# SHA-X-Core — Development Plan

**Document:** SHA-X-CORE-PLAN-001  
**Version:** 0.1-draft  
**Status:** Research roadmap

## Development principle

SHA-X-Core follows a specification-first workflow. No production implementation should be created before the algorithm's transformations and message-processing rules are fully defined. Experimental branches may be used for research, but must be clearly labeled and must not be represented as secure.

## Phase 0 — Repository foundation

- [x] Create a dedicated core repository.
- [x] Document its relationship to the main SHA-X project.
- [x] Define responsibility boundaries.
- [x] Record current parameters and unknowns.

**Exit condition:** repository structure and ownership boundaries are clear.

## Phase 1 — Freeze the algorithm profile

Research material now available:
- [Sponge security and parameter options](./SPONGE-SECURITY-OPTIONS.md) — generic bounds for the classical sponge, state/rate/capacity trade-offs, and SPONGE-DM as an alternative mode.
- [Feed-forward sponge collision cryptanalysis](./FEEDFORWARD-SPONGE-CRYPTANALYSIS.md) — a November 2026 preprint and its implications for collision analysis of SPONGE-DM/EDM.

- [ ] Approve target digest length: 1024 bits.
- [ ] Confirm 64-bit words and the external 1024-bit input chunk.
- [ ] Define target generic security levels separately for collision, preimage and second-preimage resistance.
- [ ] Compare the classical sponge with SPONGE-DM / SPONGE-EDM using the complete construction and proof, not only the abstract.
- [ ] Approve or revise state width, sponge mode, rate and capacity.
- [ ] Define a maximum message length where required by the selected security bound.
- [ ] Freeze message framing, domain separation, padding and output extraction.

**Exit condition:** the main specification contains no ambiguous or conflicting definitions for the approved profile.

## Phase 2 — Design and analyze the permutation

Research material now available:
- [Permutation design study](./PERMUTATION-DESIGN.md) — SPN, ARX and Feistel families and evaluation criteria.
- [Permutation candidate architectures](./PERMUTATION-CANDIDATES.md) — two bijective 2048-bit-state research templates.

These documents are design proposals only. They do not complete the phase: parameter selection, experiments, cryptanalysis and independent review remain outstanding.

- [ ] Define state layout and word indexing.
- [ ] Explore candidate nonlinear and diffusion layers.
- [ ] Ensure the proposed transformation is bijective if required by the mode.
- [ ] Define round constants and their derivation.
- [ ] Select a round count based on cryptanalytic analysis, not intuition alone.
- [ ] Analyze reduced-round variants.
- [ ] Document known attacks, bounds and unresolved risks.

**Exit condition:** a complete, deterministic permutation definition is ready for independent review.

## Phase 3 — Reference implementation

- [ ] Select implementation language and toolchain.
- [ ] Implement fixed-width word operations.
- [ ] Implement state representation and serialization.
- [ ] Implement the permutation exactly as specified.
- [ ] Implement framing, padding, absorption and output.
- [ ] Add clear error handling and input-length checks.

**Exit condition:** independent developers can build and run the implementation from documented instructions.

## Phase 4 — Correctness and reproducibility

- [ ] Add unit tests for word operations.
- [ ] Add intermediate-state tests for permutation rounds.
- [ ] Add boundary tests for empty, short, exact-block and multi-block inputs.
- [ ] Create known-answer test vectors.
- [ ] Add differential tests against a second implementation.
- [ ] Add fuzzing and property-based tests.

**Exit condition:** test vectors are stable, independently reproducible and versioned.

## Phase 5 — Performance evaluation

- [ ] Select baseline algorithms and equivalent output sizes.
- [ ] Benchmark multiple input sizes.
- [ ] Measure latency and throughput.
- [ ] Measure memory and binary size.
- [ ] Record platform, compiler, flags and environment.
- [ ] Publish raw benchmark data and repeatable commands.

**Exit condition:** performance claims are backed by reproducible measurements.

## Phase 6 — Security evaluation

- [ ] Evaluate avalanche and statistical behavior.
- [ ] Conduct differential and linear analysis.
- [ ] Investigate algebraic structure and invariant subspaces.
- [ ] Analyze collision and preimage security in the selected mode.
- [ ] Obtain independent cryptanalysis.
- [ ] Track findings and remediation in public documentation.

**Exit condition:** the security status and remaining limitations are documented. Passing statistical tests alone is not sufficient.

## Phase 7 — Integration

Only after the algorithm is fully specified and independently reviewed:

- [ ] Define a stable API.
- [ ] Publish a versioned library.
- [ ] Add integration tests in the parent SHA-X project.
- [ ] Evaluate use in Merkle structures and distributed-ledger components.
- [ ] Conduct a separate protocol-level security review.

## Release gates

The following labels must be used consistently:

- **Research** — design exploration; behavior may change.
- **Draft** — a complete candidate specification is under review.
- **Reference implementation** — an implementation exists and follows the draft.
- **Cryptanalysed** — independent cryptanalysis has been performed and its scope is documented.
- **Production-ready** — only after extensive independent review and an explicit release decision.

These labels are not interchangeable. A passing test suite or a fast benchmark does not establish cryptographic security.
