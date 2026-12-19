fn main() {
    assert!(!include_bytes!(env!("CARGO_BIN_FILE_TOOL")).is_empty());
}
