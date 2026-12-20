fn main() {
    let marker = std::env::var_os("SIMPLEX_TEST_PROBE_PID").unwrap();
    std::fs::write(marker, std::process::id().to_string()).unwrap();
    std::thread::sleep(std::time::Duration::from_secs(30));
}
