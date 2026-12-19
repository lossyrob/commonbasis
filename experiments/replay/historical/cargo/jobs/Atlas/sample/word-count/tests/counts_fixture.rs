use std::process::Command;

#[test]
fn counts_words_in_shared_fixture() {
    let output = Command::new(env!("CARGO_BIN_EXE_atlas-word-count"))
        .arg(atlas_word_tools::fixture_text())
        .output()
        .expect("run the workspace binary");

    assert!(output.status.success());
    assert_eq!(
        String::from_utf8(output.stdout).expect("UTF-8 output"),
        "words=3\ntest-fixtures=true\n"
    );
}
