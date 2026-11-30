#![forbid(unsafe_code)]

//! Experimental low-level primitives for the SHA-X research project.
//!
//! This crate is **not a hash-function implementation**. The SHA-X
//! permutation, round function, padding, domain separation and final
//! construction have not been specified. No digest API is exposed until
//! those rules are approved.

/// A 1024-bit input block (128 bytes).
///
/// The byte-to-word conversion currently uses big-endian order as a
/// provisional engineering convention. This is not yet a normative
/// SHA-X algorithm decision.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Block1024 {
    bytes: [u8; 128],
}

impl Block1024 {
    /// Creates a block from exactly 128 bytes.
    pub const fn new(bytes: [u8; 128]) -> Self {
        Self { bytes }
    }

    /// Returns the original block bytes.
    pub const fn as_bytes(&self) -> &[u8; 128] {
        &self.bytes
    }

    /// Parses the block into sixteen 64-bit big-endian words.
    ///
    /// Big-endian is provisional and may change when the main specification
    /// freezes the serialization format.
    pub fn to_words_be(&self) -> [u64; 16] {
        let mut words = [0_u64; 16];

        for (index, chunk) in self.bytes.chunks_exact(8).enumerate() {
            let mut word_bytes = [0_u8; 8];
            word_bytes.copy_from_slice(chunk);
            words[index] = u64::from_be_bytes(word_bytes);
        }

        words
    }
}

/// Explicit wrapper for a 64-bit unsigned machine word.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct Word64(pub u64);

impl Word64 {
    /// Bitwise exclusive OR.
    pub const fn xor(self, rhs: Self) -> Self {
        Self(self.0 ^ rhs.0)
    }

    /// Addition modulo 2^64.
    pub const fn wrapping_add(self, rhs: Self) -> Self {
        Self(self.0.wrapping_add(rhs.0))
    }

    /// Rotate left. Rust defines the rotation count modulo 64.
    pub const fn rotate_left(self, amount: u32) -> Self {
        Self(self.0.rotate_left(amount))
    }

    /// Returns the underlying integer.
    pub const fn get(self) -> u64 {
        self.0
    }

    /// Serializes the word in big-endian byte order.
    pub const fn to_be_bytes(self) -> [u8; 8] {
        self.0.to_be_bytes()
    }

    /// Serializes the word in little-endian byte order.
    pub const fn to_le_bytes(self) -> [u8; 8] {
        self.0.to_le_bytes()
    }
}

/// Candidate 2048-bit state: 32 words of 64 bits.
///
/// This type only represents storage. It does not imply that the state width,
/// layout, initialization or rate/capacity split has been finalized.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct State2048 {
    words: [u64; 32],
}

impl State2048 {
    /// Creates a zero-initialized candidate state.
    pub const fn zeroed() -> Self {
        Self { words: [0_u64; 32] }
    }

    /// Creates a candidate state from its 32 words.
    pub const fn from_words(words: [u64; 32]) -> Self {
        Self { words }
    }

    /// Returns an immutable view of the state words.
    pub const fn words(&self) -> &[u64; 32] {
        &self.words
    }

    /// Returns a mutable view of the state words.
    ///
    /// This exposes storage only; no cryptographic transformation is applied.
    pub fn words_mut(&mut self) -> &mut [u64; 32] {
        &mut self.words
    }
}
