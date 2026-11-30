#!/usr/bin/env python3
"""Round-trip checks for the two SHA-X permutation research templates.

All schedules and constants in this file are deterministic test fixtures.
They are NOT proposed cryptographic parameters and must not be used in a
normative SHA-X implementation.

The tests verify only that the coded candidate transformations invert one
another. They do not evaluate cryptographic strength.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence

MASK64 = (1 << 64) - 1
WORD_COUNT = 32
STATE_BITS = WORD_COUNT * 64
SEED = 0x53484158

PRESENT_SBOX: tuple[int, ...] = (
    0xC, 0x5, 0x6, 0xB,
    0x9, 0x0, 0xA, 0xD,
    0x3, 0xE, 0xF, 0x8,
    0x4, 0x7, 0x1, 0x2,
)

INVERSE_SBOX: tuple[int, ...] = tuple(
    PRESENT_SBOX.index(value) for value in range(16)
)

State = list[int]
Pair = tuple[int, int]
RotationSchedule = dict[tuple[int, int], tuple[int, int]]
FeistelSchedule = dict[tuple[int, int], tuple[int, int, int, int]]


def rotate_left_64(value: int, amount: int) -> int:
    """Rotate a 64-bit word left by an amount in the range 0..63."""
    amount %= 64
    value &= MASK64
    if amount == 0:
        return value
    return ((value << amount) | (value >> (64 - amount))) & MASK64


def pair_indices(stage: int) -> tuple[Pair, ...]:
    """Return the disjoint hypercube pairs for one of the five stages."""
    if not 0 <= stage < 5:
        raise ValueError("Stage must be in the range 0..4.")

    return tuple(
        (left, left ^ (1 << stage))
        for left in range(WORD_COUNT)
        if ((left >> stage) & 1) == 0
    )


def make_rotation_schedule(seed: int) -> RotationSchedule:
    """Build a deterministic, non-normative P_X-1 test schedule."""
    generator = random.Random(seed)
    schedule: RotationSchedule = {}

    for stage in range(5):
        for left, _right in pair_indices(stage):
            schedule[stage, left] = (
                generator.randrange(1, 64),
                generator.randrange(1, 64),
            )

    return schedule


def make_round_constants(seed: int) -> tuple[int, ...]:
    """Create test-only round constants."""
    generator = random.Random(seed)
    return tuple(generator.getrandbits(64) for _ in range(WORD_COUNT))


def substitute_nibbles(state: Sequence[int], sbox: Sequence[int]) -> State:
    """Apply a 4-bit S-box independently to all 512 state nibbles."""
    if len(state) != WORD_COUNT or len(sbox) != 16:
        raise ValueError("Invalid state width or S-box size.")

    output: State = []
    for word in state:
        mapped = 0
        for nibble_index in range(16):
            nibble = (word >> (4 * nibble_index)) & 0xF
            mapped |= sbox[nibble] << (4 * nibble_index)
        output.append(mapped & MASK64)

    return output


def p_x1_linear_layer(
    state: Sequence[int],
    schedule: RotationSchedule,
    *,
    inverse: bool = False,
) -> State:
    """Apply the P_X-1 reversible word-pair shear network or its inverse."""
    if len(state) != WORD_COUNT:
        raise ValueError(f"Expected {WORD_COUNT} words.")

    words = [word & MASK64 for word in state]
    stages = reversed(range(5)) if inverse else range(5)

    for stage in stages:
        for left, right in pair_indices(stage):
            alpha, beta = schedule[stage, left]

            if inverse:
                x_new = words[left]
                y_new = words[right]
                y = y_new ^ rotate_left_64(x_new, beta)
                x = x_new ^ rotate_left_64(y, alpha)
                words[left], words[right] = x & MASK64, y & MASK64
            else:
                x = words[left]
                y = words[right]
                x_new = x ^ rotate_left_64(y, alpha)
                y_new = y ^ rotate_left_64(x_new, beta)
                words[left], words[right] = x_new & MASK64, y_new & MASK64

    return words


def p_x1_round(
    state: Sequence[int],
    constants: Sequence[int],
    schedule: RotationSchedule,
    *,
    inverse: bool = False,
) -> State:
    """Apply one SPN research round or its inverse."""
    if len(constants) != WORD_COUNT:
        raise ValueError(f"Expected {WORD_COUNT} round constants.")

    if inverse:
        unlinearized = p_x1_linear_layer(state, schedule, inverse=True)
        unsubstituted = substitute_nibbles(unlinearized, INVERSE_SBOX)
        return [
            (word ^ constant) & MASK64
            for word, constant in zip(unsubstituted, constants, strict=True)
        ]

    added = [
        (word ^ constant) & MASK64
        for word, constant in zip(state, constants, strict=True)
    ]
    substituted = substitute_nibbles(added, PRESENT_SBOX)
    return p_x1_linear_layer(substituted, schedule)


def make_feistel_schedule(seed: int) -> FeistelSchedule:
    """Build deterministic, non-normative P_X-2 test parameters."""
    generator = random.Random(seed)
    schedule: FeistelSchedule = {}

    for stage in range(5):
        for left, _right in pair_indices(stage):
            a, b, c = (generator.randrange(1, 64) for _ in range(3))
            constant = generator.getrandbits(64)
            schedule[stage, left] = (a, b, c, constant)

    return schedule


def arx_branch(
    value: int,
    parameters: tuple[int, int, int, int],
) -> int:
    """Test-only ARX branch function from the P_X-2 candidate template."""
    a, b, c, constant = parameters
    first = rotate_left_64(value, a)
    second = rotate_left_64(value, b)
    third = rotate_left_64(value, c)
    return ((first + second) & MASK64) ^ third ^ constant


def p_x2_macro_round(
    state: Sequence[int],
    schedule: FeistelSchedule,
    *,
    inverse: bool = False,
) -> State:
    """Apply one five-stage ARX-Feistel macro-round or its inverse."""
    if len(state) != WORD_COUNT:
        raise ValueError(f"Expected {WORD_COUNT} words.")

    words = [word & MASK64 for word in state]
    stages = reversed(range(5)) if inverse else range(5)

    for stage in stages:
        for left, right in pair_indices(stage):
            parameters = schedule[stage, left]
            x_value = words[left]
            y_value = words[right]

            if inverse:
                old_y = x_value
                old_x = (y_value - arx_branch(old_y, parameters)) & MASK64
                words[left], words[right] = old_x, old_y
            else:
                new_x = y_value
                new_y = (x_value + arx_branch(y_value, parameters)) & MASK64
                words[left], words[right] = new_x, new_y

    return words


def make_test_states() -> list[State]:
    """Return boundary patterns and reproducible pseudo-random states."""
    states = [
        [0] * WORD_COUNT,
        [MASK64] * WORD_COUNT,
        [0xAAAAAAAAAAAAAAAA] * WORD_COUNT,
        [0x5555555555555555] * WORD_COUNT,
        [1 << (index % 64) for index in range(WORD_COUNT)],
    ]

    generator = random.Random(SEED ^ 0xA5A5A5A5)
    states.extend(
        [generator.getrandbits(64) for _ in range(WORD_COUNT)]
        for _ in range(100)
    )

    return states


def check_round_trip(
    name: str,
    forward: Callable[[Sequence[int]], State],
    inverse: Callable[[Sequence[int]], State],
    states: Sequence[State],
) -> None:
    """Verify that inverse(forward(state)) restores every test state."""
    for index, state in enumerate(states):
        restored = inverse(forward(state))
        if restored != state:
            raise AssertionError(f"{name} inverse failed on test state {index}.")


def main() -> None:
    # Every stage must partition all 32 word positions into 16 disjoint pairs.
    for stage in range(5):
        pairs = pair_indices(stage)
        paired_indices = [index for pair in pairs for index in pair]
        if len(pairs) != 16 or sorted(paired_indices) != list(range(WORD_COUNT)):
            raise AssertionError(f"Stage {stage} is not a 16-pair partition.")

    states = make_test_states()
    p_x1_schedule = make_rotation_schedule(SEED)
    p_x1_constants = make_round_constants(SEED ^ 0x11111111)
    p_x2_schedule = make_feistel_schedule(SEED ^ 0x22222222)

    check_round_trip(
        "P_X-1 SPN round",
        lambda value: p_x1_round(value, p_x1_constants, p_x1_schedule),
        lambda value: p_x1_round(
            value, p_x1_constants, p_x1_schedule, inverse=True
        ),
        states,
    )

    check_round_trip(
        "P_X-2 ARX-Feistel macro-round",
        lambda value: p_x2_macro_round(value, p_x2_schedule),
        lambda value: p_x2_macro_round(value, p_x2_schedule, inverse=True),
        states,
    )

    print("SHA-X candidate round-trip checks")
    print(f"state width: {STATE_BITS} bits ({WORD_COUNT} x 64-bit words)")
    print(f"test states per candidate: {len(states)}")
    print("P_X-1 SPN round inverse: passed")
    print("P_X-2 ARX-Feistel macro-round inverse: passed")
    print("Note: test schedules are arbitrary fixtures, not cryptographic parameters.")
    print("Note: invertibility is necessary for this sponge design, not sufficient for security.")


if __name__ == "__main__":
    main()
