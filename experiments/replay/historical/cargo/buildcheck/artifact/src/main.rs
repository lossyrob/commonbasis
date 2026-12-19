fn main() {
    #[cfg(feature = "producer")]
    assert!(!include_bytes!(env!("CARGO_BIN_FILE_PRODUCER")).is_empty());
}
