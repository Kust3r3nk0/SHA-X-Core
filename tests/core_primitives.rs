use sha_x_core::{Block1024, State2048, Word64};

#[test]
fn word_xor_is_bitwise() {
    assert_eq!(Word64(0b1010).xor(Word64(0b1100)).get(), 0b0110);
}

#[test]
fn word_addition_wraps_modulo_2_pow_64() {
    assert_eq!(Word64(u64::MAX).wrapping_add(Word64(1)).get(), 0);
}

#[test]
fn word_rotation_matches_expected_value() {
    assert_eq!(
        Word64(0x0123_4567_89AB_CDEF).rotate_left(8).get(),
        0x2345_6789_ABCD_EF01,
    );
    assert_eq!(Word64(7).rotate_left(64).get(), 7);
}

#[test]
fn word_serialization_has_explicit_endianness() {
    let word = Word64(0x0123_4567_89AB_CDEF);
    assert_eq!(
        word.to_be_bytes(),
        [0x01, 0x23, 0x45, 0x67, 0x89, 0xAB, 0xCD, 0xEF],
    );
    assert_eq!(
        word.to_le_bytes(),
        [0xEF, 0xCD, 0xAB, 0x89, 0x67, 0x45, 0x23, 0x01],
    );
}

#[test]
fn block_parses_sixteen_big_endian_words() {
    let mut bytes = [0_u8; 128];
    bytes[..8].copy_from_slice(&[0x01, 0x23, 0x45, 0x67, 0x89, 0xAB, 0xCD, 0xEF]);
    bytes[120..].copy_from_slice(&[0xFE, 0xDC, 0xBA, 0x98, 0x76, 0x54, 0x32, 0x10]);

    let block = Block1024::new(bytes);
    let words = block.to_words_be();

    assert_eq!(words.len(), 16);
    assert_eq!(words[0], 0x0123_4567_89AB_CDEF);
    assert_eq!(words[15], 0xFEDC_BA98_7654_3210);
}

#[test]
fn all_ones_block_parses_to_all_ones_words() {
    let block = Block1024::new([0xFF; 128]);
    assert_eq!(block.to_words_be(), [u64::MAX; 16]);
}

#[test]
fn candidate_state_stores_exactly_thirty_two_words() {
    let mut state = State2048::zeroed();
    state.words_mut()[31] = u64::MAX;

    assert_eq!(state.words().len(), 32);
    assert_eq!(state.words()[0], 0);
    assert_eq!(state.words()[31], u64::MAX);
}
