fn main() {
    assert_eq!(library::value(), if cfg!(feature = "use-derive") { 11 } else { 7 });
}
