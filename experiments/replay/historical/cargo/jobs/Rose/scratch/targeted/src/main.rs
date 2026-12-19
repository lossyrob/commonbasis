fn main() {
    #[cfg(feature = "tool")]
    assert!(!include_bytes!(env!("CARGO_BIN_FILE_TOOL")).is_empty());
    #[cfg(not(feature = "tool"))]
    assert!(option_env!("CARGO_BIN_FILE_TOOL").is_none());
}
