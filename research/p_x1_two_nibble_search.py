#!/usr/bin/env python3
"""Deterministic two-active-nibble search for the P_X-1 linear layer.

This is a bounded diagnostic, not an exact branch-number computation.
It exhausts all pairs of nibble positions with value 1 and then samples
two-position inputs with all nonzero nibble values using a fixed PRNG seed.
"""

from __future__ import annotations

import random
import statistics

from p_x1_linear_diffusion import (
    RESEARCH_SEED,
    WORD_COUNT,
    apply_linear_layer,
    make_schedule,
)

NIBBLES_PER_WORD = 16
STATE_NIBBLES = WORD_COUNT * NIBBLES_PER_WORD
RANDOM_CASES = 100_000
SAMPLE_SEED = RESEARCH_SEED ^ 0xD1FF


def make_two_nibble_state(first_position: int, first_value: int,
                          second_position: int, second_value: int) -> list[int]:
    """Build a state with two distinct nonzero input nibbles."""
    if first_position == second_position:
        raise ValueError("The two nibble positions must be distinct.")
    if not (0 <= first_position < STATE_NIBBLES):
        raise ValueError("First nibble position is out of range.")
    if not (0 <= second_position < STATE_NIBBLES):
        raise ValueError("Second nibble position is out of range.")
    if not (1 <= first_value <= 0xF and 1 <= second_value <= 0xF):
        raise ValueError("Input nibble values must be in the range 1..15.")

    state = [0] * WORD_COUNT
    first_word, first_nibble = divmod(first_position, NIBBLES_PER_WORD)
    second_word, second_nibble = divmod(second_position, NIBBLES_PER_WORD)
    state[first_word] |= first_value << (4 * first_nibble)
    state[second_word] |= second_value << (4 * second_nibble)
    return state


def active_nibble_count(state: list[int]) -> int:
    """Count nonzero 4-bit cells in a 2048-bit state."""
    return sum(
        1 for word in state
        for shift in range(0, 64, 4)
        if ((word >> shift) & 0xF) != 0
    )


def main() -> None:
    alpha, beta = make_schedule(RESEARCH_SEED)
    exhaustive_outputs: list[int] = []
    exhaustive_min_sum = 33
    exhaustive_witness = None

    # Exhaust all C(512, 2) position pairs for fixed input values (1, 1).
    for first_position in range(STATE_NIBBLES):
        for second_position in range(first_position + 1, STATE_NIBBLES):
            state = make_two_nibble_state(first_position, 1, second_position, 1)
            output_active = active_nibble_count(
                apply_linear_layer(state, alpha, beta)
            )
            exhaustive_outputs.append(output_active)
            branch_sum = 2 + output_active
            if branch_sum < exhaustive_min_sum:
                exhaustive_min_sum = branch_sum
                exhaustive_witness = (first_position, second_position, output_active)

    generator = random.Random(SAMPLE_SEED)
    sampled_outputs: list[int] = []
    sampled_min_sum = 33
    sampled_witness = None

    for _ in range(RANDOM_CASES):
        first_position, second_position = generator.sample(
            range(STATE_NIBBLES), 2
        )
        first_value = generator.randrange(1, 16)
        second_value = generator.randrange(1, 16)
        state = make_two_nibble_state(
            first_position, first_value, second_position, second_value
        )
        output_active = active_nibble_count(
            apply_linear_layer(state, alpha, beta)
        )
        sampled_outputs.append(output_active)
        branch_sum = 2 + output_active
        if branch_sum < sampled_min_sum:
            sampled_min_sum = branch_sum
            sampled_witness = (
                first_position, first_value, second_position,
                second_value, output_active
            )

    print("P_X-1 two-active-nibble diffusion search")
    print(f"research-only schedule seed: 0x{RESEARCH_SEED:08X}")
    print(f"exhaustive fixed-value position pairs: {len(exhaustive_outputs)}")
    print(
        "fixed-value output active nibbles (min/median/mean/max): "
        f"{min(exhaustive_outputs)}/{statistics.median(exhaustive_outputs)}/"
        f"{statistics.fmean(exhaustive_outputs):.3f}/{max(exhaustive_outputs)}"
    )
    print(f"fixed-value minimum input+output activity: {exhaustive_min_sum}")
    print(f"fixed-value witness (positions, output count): {exhaustive_witness}")
    print(f"deterministic random two-nibble cases: {RANDOM_CASES}")
    print(
        "sampled output active nibbles (min/median/mean/max): "
        f"{min(sampled_outputs)}/{statistics.median(sampled_outputs)}/"
        f"{statistics.fmean(sampled_outputs):.3f}/{max(sampled_outputs)}"
    )
    print(f"sampled minimum input+output activity: {sampled_min_sum}")
    print(f"sampled witness (pos, value, pos, value, output): {sampled_witness}")
    print(
        "Interpretation: exhaustive only for fixed input values (1, 1), "
        "plus deterministic sampling over nonzero values; not an exact "
        "branch-number proof."
    )


if __name__ == "__main__":
    main()
