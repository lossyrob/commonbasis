pub fn value() -> u32 {
    #[cfg(feature = "derive")]
    { host_macro::value!() }
    #[cfg(not(feature = "derive"))]
    { 7 }
}
