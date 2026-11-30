#!/usr/bin/env python3
"""Preliminary diffusion probe for the P_X-1 reversible word mixer.

The rotation schedule is generated deterministically from a research seed.
It is an experimental schedule only: it is not a cryptographic parameter
set and must not be copied into a normative SHA-X specification.
"""

from __future__ import annotations

import random
import statistics
from typing import TypeAlias

MASK64 = (1 << 64) - 1
WORD_COUNT = 32
STATE_BITS = WORD_COUNT * 64
RESEARCH_SEED = 0x53484158

RotationSchedule: TypeAlias = dict[tuple[int, int], int]


def rotate_left_64(value: int, amount: int) -> int:
    """Rotate a 64-bit word left by an amount in the range 0..63."""
    amount %= 64
    if amount == 0:
        return value & MASK64
    return ((value << amount) | (value >> (64 - amount))) & MASK64


def make_schedule(seed: int) -> tuple[RotationSchedule, RotationSchedule]:
    """Create deterministic, non-normative rotation offsets for one probe."""
    generator = random.Random(seed)
    alpha: RotationSchedule = {}
    beta: RotationSchedule = {}

    for stage in range(5):
        for left_index in range(WORD_COUNT):
            if ((left_index >> stage) & 1) == 0:
                key = (stage, left_index)
                alpha[key] = generator.randrange(1, 64)
                beta[key] = generator.randrange(1, 64)

    return alpha, beta


def apply_linear_layer(
    state: list[int],
    alpha: RotationSchedule,
    beta: RotationSchedule,
) -> list[int]:
    """Apply five stages of reversible pair shears."""
    if len(state) != WORD_COUNT:
        raise ValueError(f"Expected {WORD_COUNT} words, got {len(state)}.")

    words = [word & MASK64 for word in state]

    for stage in range(5):
        for left_index in range(WORD_COUNT):
            if ((left_index >> stage) & 1) == 0:
                right_index = left_index ^ (1 << stage)
                x = words[left_index]
                y = words[right_index]

                x_new = x ^ rotate_left_64(y, alpha[stage, left_index])
                y_new = y ^ rotate_left_64(x_new, beta[stage, left_index])

                words[left_index] = x_new
                words[right_index] = y_new

    return words


def invert_linear_layer(
    state: list[int],
    alpha: RotationSchedule,
    beta: RotationSchedule,
) -> list[int]:
    """Apply the exact inverse of the five-stage pair-shear network."""
    if len(state) != WORD_COUNT:
        raise ValueError(f"Expected {WORD_COUNT} words, got {len(state)}.")

    words = [word & MASK64 for word in state]

    for stage in reversed(range(5)):
        for left_index in range(WORD_COUNT):
            if ((left_index >> stage) & 1) == 0:
                right_index = left_index ^ (1 << stage)
                x_new = words[left_index]
                y_new = words[right_index]

                y = y_new ^ rotate_left_64(x_new, beta[stage, left_index])
                x = x_new ^ rotate_left_64(y, alpha[stage, left_index])

                words[left_index] = x
                words[right_index] = y

    return words


def hamming_weight(state: list[int]) -> int:
    """Return the total number of set bits in a 2048-bit state."""
    return sum(word.bit_count() for word in state)


def main() -> None:
    alpha, beta = make_schedule(RESEARCH_SEED)

    output_weights: list[int] = []
    active_word_counts: list[int] = []
    active_nibble_outputs: list[int] = []

    # Exhaustively test all 2048 one-bit input differences.
    for input_bit in range(STATE_BITS):
        state = [0] * WORD_COUNT
        state[input_bit // 64] = 1 << (input_bit % 64)

        output = apply_linear_layer(state, alpha, beta)
        output_weights.append(hamming_weight(output))
        active_word_counts.append(sum(word != 0 for word in output))

    # Exhaustively test all nonzero values in each of the 512 input nibbles.
    for word_index in range(WORD_COUNT):
        for nibble_index in range(16):
            shift = 4 * nibble_index
            for nibble_value in range(1, 16):
                state = [0] * WORD_COUNT
                state[word_index] = nibble_value << shift
                output = apply_linear_layer(state, alpha, beta)
                active_nibbles = sum(
                    1
                    for word in output
                    for output_shift in range(0, 64, 4)
                    if ((word >> output_shift) & 0xF) != 0
                )
                active_nibble_outputs.append(active_nibbles)

    # Check the inverse on deterministic pseudo-random full states.
    generator = random.Random(RESEARCH_SEED ^ 0xA5A5A5A5)
    for sample_index in range(100):
        state = [generator.getrandbits(64) for _ in range(WORD_COUNT)]
        recovered = invert_linear_layer(
            apply_linear_layer(state, alpha, beta), alpha, beta
        )
        if recovered != state:
            raise AssertionError(
                f"Inverse round-trip failed for sample {sample_index}."
            )

    print("P_X-1 linear-layer preliminary diffusion probe")
    print(f"research-only schedule seed: 0x{RESEARCH_SEED:08X}")
    print(f"single-bit input differences tested: {STATE_BITS}")
    print("inverse round-trip checks: 100/100 passed")
    print(
        "output Hamming weight (min/median/mean/max): "
        f"{min(output_weights)}/"
        f"{statistics.median(output_weights)}/"
        f"{statistics.fmean(output_weights):.3f}/"
        f"{max(output_weights)}"
    )
    print(
        "active output words (min/median/max): "
        f"{min(active_word_counts)}/"
        f"{statistics.median(active_word_counts)}/"
        f"{max(active_word_counts)}"
    )
    print("single-active-nibble input cases tested: 7680")
    print(
        "active output nibbles (min/median/mean/max): "
        f"{min(active_nibble_outputs)}/"
        f"{statistics.median(active_nibble_outputs)}/"
        f"{statistics.fmean(active_nibble_outputs):.3f}/"
        f"{max(active_nibble_outputs)}"
    )
    print(
        "single-nibble branch-sum minimum (input + output active nibbles): "
        f"{1 + min(active_nibble_outputs)}"
    )
    print("Interpretation: single-input diagnostics only; not a branch-number proof.")


if __name__ == "__main__":
    main()
