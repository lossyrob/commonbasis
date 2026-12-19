fn main() {
    let text = std::env::args().nth(1).expect("pass a string to count");
    println!("words={}", atlas_word_tools::word_count(&text));
    println!(
        "test-fixtures={}",
        atlas_word_tools::test_fixtures_enabled()
    );
}
