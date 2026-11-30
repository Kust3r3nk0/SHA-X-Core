#!/usr/bin/env python3
"""Exhaustive component checks for the PRESENT 4-bit S-box used in P_X-1 research.

This script verifies properties of the 4-bit S-box only. It does not analyze
or establish the security of a SHA-X permutation or hash construction.
"""

from __future__ import annotations

SBOX: tuple[int, ...] = (
    0xC, 0x5, 0x6, 0xB,
    0x9, 0x0, 0xA, 0xD,
    0x3, 0xE, 0xF, 0x8,
    0x4, 0x7, 0x1, 0x2,
)

WIDTH = 4
SIZE = 1 << WIDTH
MASK = SIZE - 1


def parity(value: int) -> int:
    """Return the parity (0 or 1) of an integer."""
    return value.bit_count() & 1


def build_inverse_sbox(sbox: tuple[int, ...]) -> tuple[int, ...]:
    """Build the inverse of a 4-bit permutation, rejecting invalid tables."""
    if len(sbox) != SIZE or any(value < 0 or value > MASK for value in sbox):
        raise ValueError("S-box must contain exactly 16 values in the range 0..15.")

    if len(set(sbox)) != SIZE:
        raise ValueError("S-box is not bijective.")

    inverse = [0] * SIZE
    for input_value, output_value in enumerate(sbox):
        inverse[output_value] = input_value

    return tuple(inverse)


def differential_distribution_table(
    sbox: tuple[int, ...],
) -> tuple[tuple[int, ...], ...]:
    """Return DDT[dx][dy] = count of x with S(x) XOR S(x XOR dx) = dy."""
    table = [[0] * SIZE for _ in range(SIZE)]

    for dx in range(SIZE):
        for x in range(SIZE):
            dy = sbox[x] ^ sbox[x ^ dx]
            table[dx][dy] += 1

    return tuple(tuple(row) for row in table)


def walsh_coefficient(
    sbox: tuple[int, ...],
    input_mask: int,
    output_mask: int,
) -> int:
    """Compute the unnormalized Walsh coefficient for one mask pair."""
    total = 0
    for x in range(SIZE):
        bit = parity(input_mask & x) ^ parity(output_mask & sbox[x])
        total += 1 if bit == 0 else -1
    return total


def main() -> None:
    inverse = build_inverse_sbox(SBOX)

    # Verify the inverse for every possible 4-bit input.
    for value in range(SIZE):
        if inverse[SBOX[value]] != value or SBOX[inverse[value]] != value:
            raise AssertionError(f"Inverse check failed at value {value}.")

    ddt = differential_distribution_table(SBOX)
    max_ddt = max(
        ddt[dx][dy]
        for dx in range(1, SIZE)
        for dy in range(SIZE)
    )

    max_abs_walsh = max(
        abs(walsh_coefficient(SBOX, input_mask, output_mask))
        for input_mask in range(1, SIZE)
        for output_mask in range(1, SIZE)
    )

    # Regression checks for the published PRESENT S-box component metrics.
    if max_ddt != 4:
        raise AssertionError(f"Unexpected maximum DDT entry: {max_ddt}")
    if max_abs_walsh != 8:
        raise AssertionError(
            f"Unexpected maximum absolute Walsh coefficient: {max_abs_walsh}"
        )

    print("PRESENT 4-bit S-box component check")
    print(f"bijective: yes")
    print(f"inverse verified for all {SIZE} inputs: yes")
    print(f"maximum DDT entry for nonzero input difference: {max_ddt}")
    print(f"maximum absolute nontrivial Walsh coefficient: {max_abs_walsh}")


if __name__ == "__main__":
    main()
