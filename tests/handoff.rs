use serde_json::Value;
use std::{
    env, fs,
    path::Path,
    process::{Command, Output},
};
use tempfile::TempDir;
use uuid::Uuid;

fn client(home: &Path) -> Command {
    let mut command = Command::new(env!("CARGO_BIN_EXE_simplex"));
    command
        .env("SIMPLEX_HOME", home)
        .env_remove("SIMPLEX_PROJECT")
        .env_remove("SIMPLEX_BACKEND")
        .env_remove("SIMPLEX_TEST_UNSET")
        .env_remove("SIMPLEX_RUN");
    command
}

fn result(output: Output) -> Value {
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let mut response: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(
        response.as_object_mut().unwrap().remove("format"),
        Some(1.into())
    );
    response
}

fn ok(home: &Path, args: &[&str]) -> Value {
    result(client(home).args(args).output().unwrap())
}

fn rejected(home: &Path, args: &[&str], reason: &str) {
    let output = client(home).args(args).output().unwrap();
    let err = String::from_utf8_lossy(&output.stderr);
    assert!(
        !output.status.success() && output.stdout.is_empty() && err.contains(reason),
        "{output:?}"
    );
}

fn race(homes: [&Path; 2], args: &[&str]) -> [Value; 2] {
    let writers = homes.map(|home| {
        client(home)
            .args(args)
            .stdout(std::process::Stdio::piped())
            .stderr(std::process::Stdio::piped())
            .spawn()
            .unwrap()
    });
    writers.map(|p| result(p.wait_with_output().unwrap()))
}

// Each invocation is a fresh process. No in-memory connection, session or
// receipt cache can supply what the next participant sees.
fn handoff(a: &Path, b: &Path) {
    let name = format!("demo-{}", Uuid::new_v4());
    let project = ok(a, &["project", "create", &name]);
    let id = project["id"].as_str().unwrap();
    assert_eq!(ok(b, &["project", "show", &name]), project);
    rejected(b, &["project", "create", &name], "already exists");
    let note = "Two jobs wrote to the same output file.";
    let sent = client(a)
        .args(["--project", id, "note", note, "--run", "A"])
        .output()
        .unwrap();
    // Lose stdout. The key announced before submission suffices to recover.
    let stderr = String::from_utf8(sent.stderr).unwrap();
    let request = stderr.split("request=").nth(1).unwrap().trim();
    let original = ok(a, &["--project", id, "receipt", "--request", request]);
    assert_eq!(original["finding"]["note"], note);
    assert_eq!(original["state"], "pending");
    let received = original["received_at"].as_str().unwrap();
    assert_eq!(
        received.replace(|c: char| c.is_ascii_digit(), "0"),
        "0000-00-00T00:00:00.000Z"
    );
    assert_eq!(original["run"], "A");
    assert!(original["finding"]["relation"].is_null());
    assert_eq!(
        ok(a, &["--project", id, "note", note, "--request", request]),
        original
    );
    rejected(
        a,
        &["--project", id, "note", "different", "--request", request],
        "request_conflict",
    );

    let pending = ok(b, &["--project", id, "inbox"]);
    assert_eq!(pending["receipts"], serde_json::json!([original]));
    let first = pending["receipts"][0]["receipt"].as_str().unwrap();
    let response = result(
        client(b)
            .env("SIMPLEX_PROJECT", &name)
            .env("SIMPLEX_RUN", "B")
            .args([
                "note",
                "They used different directories.",
                "--challenges",
                first,
                "--source",
                "jobs.conf",
                "--revision",
                "build-8",
            ])
            .output()
            .unwrap(),
    );
    assert_eq!(response["event"], 2);
    assert_eq!(response["run"], "B");
    assert_eq!(response["finding"]["relation"]["challenges"], first);
    assert_eq!(response["finding"]["source_revision"], "build-8");
    assert_eq!(
        ok(a, &["--project", id, "inbox"])["receipts"],
        serde_json::json!([original, response])
    );
    assert_eq!(ok(a, &["--project", id, "receipt", first]), original);

    let other = ok(b, &["project", "create", &format!("{name}-other")]);
    let other_id = other["id"].as_str().unwrap();
    rejected(b, &["--project", other_id, "receipt", first], "not found");
    rejected(
        b,
        &[
            "--project",
            other_id,
            "note",
            "correction",
            "--corrects",
            first,
        ],
        "not found",
    );
    assert_eq!(ok(b, &["--project", other_id, "inbox"])["through"], 0);

    let page = ok(a, &["--project", id, "inbox", "--limit", "1"]);
    assert_eq!(page["through"], 2);
    let cursor = page["next_cursor"].as_str().unwrap();
    rejected(
        a,
        &["--project", other_id, "inbox", "--cursor", cursor],
        "different project",
    );
    let key = Uuid::new_v4().to_string();
    let args = ["--project", id, "note", note, "--request", &key];
    let [left, right] = race([a, b], &args);
    assert_eq!(left, right);
    assert_eq!(left["event"], 3);
    assert_ne!(left["receipt"], first);
    let last = ok(b, &["--project", id, "inbox", "--cursor", cursor]);
    assert_eq!(last["receipts"], serde_json::json!([response]));
    assert!(last["next_cursor"].is_null());
    assert_eq!(
        ok(a, &["--project", id, "inbox", "--after", "2"])["receipts"],
        serde_json::json!([left])
    );
    assert_eq!(ok(a, &["--project", id, "inbox"])["through"], 3);

    let mut events = race(
        [a, b],
        &[
            "--project",
            id,
            "note",
            "A separate report.",
            "--corroborates",
            first,
        ],
    )
    .map(|row| row["event"].as_i64().unwrap());
    events.sort();
    assert_eq!(events, [4, 5]);
    let correction = ok(
        a,
        &[
            "--project",
            id,
            "note",
            "Only the second job wrote it.",
            "--corrects",
            first,
        ],
    );
    assert_eq!(correction["finding"]["relation"]["corrects"], first);
    assert_eq!(ok(b, &["--project", id, "receipt", first]), original);
}

fn late_challenge(writer: &Path, reader: &Path) {
    let project = ok(
        writer,
        &["project", "create", &format!("late-{}", Uuid::new_v4())],
    );
    let id = project["id"].as_str().unwrap();
    assert_eq!(
        ok(reader, &["--project", id])["threads"],
        serde_json::json!([])
    );
    let note = "Test compatibility before the next patch.";
    let original = ok(writer, &["--project", id, "note", note]);
    let first = original["receipt"].as_str().unwrap();
    let independent = ok(
        writer,
        &["--project", id, "note", "An independent check passed."],
    );
    let scan = ok(reader, &["--project", id, "inbox", "--limit", "1"]);
    let before = ok(reader, &["--project", id, "view", "--limit", "1"]);
    rejected(
        reader,
        &[
            "--project",
            id,
            "inbox",
            "--cursor",
            before["next_cursor"].as_str().unwrap(),
        ],
        "expected an inbox cursor",
    );
    rejected(
        reader,
        &[
            "--project",
            id,
            "view",
            "--cursor",
            scan["next_cursor"].as_str().unwrap(),
        ],
        "expected a view cursor",
    );
    assert_eq!(before["through"], 2);
    assert_eq!(before["unlinked_pending"], 2);
    let challenge = ok(
        writer,
        &[
            "--project",
            id,
            "note",
            "Check before the first migration.",
            "--challenges",
            first,
        ],
    );

    // The cold invocation gets no record ID, hint or prior cursor.
    let now = ok(reader, &["--project", id]);
    assert_eq!(now["through"], 3);
    assert_eq!(now["unlinked_pending"], 1);
    assert_eq!(now["threads"][0]["original"], original);
    assert_eq!(now["threads"][0]["replies"], serde_json::json!([challenge]));
    assert_eq!(now["threads"][1]["original"], independent);
    assert_eq!(now["threads"][1]["replies"], serde_json::json!([]));
    let short = ok(reader, &["--project", id, "view", "--limit", "1"]);
    assert_eq!(short["threads"][0], now["threads"][0]);
    let old = ok(
        reader,
        &[
            "--project",
            id,
            "view",
            "--cursor",
            before["next_cursor"].as_str().unwrap(),
        ],
    );
    assert_eq!(old["threads"][0]["original"], original);
    assert_eq!(old["threads"][0]["replies"], serde_json::json!([]));
    assert_eq!(old["unlinked_pending"], 2);
    let old_inbox = ok(
        reader,
        &[
            "--project",
            id,
            "inbox",
            "--cursor",
            scan["next_cursor"].as_str().unwrap(),
        ],
    );
    assert_eq!(old_inbox["receipts"], serde_json::json!([independent]));
    assert_eq!(ok(reader, &["--project", id, "receipt", first]), original);
    assert_eq!(
        ok(
            writer,
            &[
                "--project",
                id,
                "note",
                note,
                "--request",
                original["request"].as_str().unwrap()
            ]
        ),
        original
    );
    let second = challenge["receipt"].as_str().unwrap();
    let correction = ok(
        writer,
        &[
            "--project",
            id,
            "note",
            "Only on the warm path.",
            "--corrects",
            second,
        ],
    );
    for focus in [first, second] {
        let thread = ok(reader, &["--project", id, "view", focus]);
        assert_eq!(
            thread["threads"][0]["replies"],
            serde_json::json!([challenge, correction])
        );
        assert!(thread["next_cursor"].is_null());
    }
    let other = ok(
        reader,
        &["project", "create", &format!("other-{}", Uuid::new_v4())],
    );
    let other_id = other["id"].as_str().unwrap();
    rejected(reader, &["--project", other_id, "view", first], "not found");
    rejected(
        reader,
        &[
            "--project",
            other_id,
            "view",
            "--cursor",
            short["next_cursor"].as_str().unwrap(),
        ],
        "different project",
    );
}

#[test]
fn local_handoff() {
    let dir = TempDir::new().unwrap();
    let home = dir.path().join("a home #1");
    rejected(&home, &["--project", "absent", "inbox"], "no local store");
    assert!(!home.exists());
    handoff(&home, &home);
    late_challenge(&home, &home);
    ok(&home, &["migrate"]);
    rejected(&home, &["--project", "absent", "inbox"], "unknown project");
}

#[test]
fn concurrent_profile_edits_preserve_every_successful_update() {
    let dir = TempDir::new().unwrap();
    let home = dir.path();
    let url = "postgresql://user@example.org/db";
    ok(home, &["backend", "add", "lab", "--postgres", url]);
    let names: Vec<_> = (0..8).map(|i| format!("team-{i}")).collect();
    let start = std::sync::Barrier::new(names.len() + 1);
    std::thread::scope(|scope| {
        for name in &names {
            scope.spawn(|| {
                start.wait();
                ok(home, &["backend", "add", name, "--postgres", url]);
            });
        }
        start.wait();
        ok(home, &["backend", "default", "lab"]);
    });
    let config = ok(home, &["backend", "list"]);
    assert_eq!(config["default"], "lab");
    let profiles = config["postgres"].as_array().unwrap();
    assert!(profiles.contains(&serde_json::json!("lab")));
    for name in names {
        assert!(profiles.contains(&serde_json::json!(name)), "lost {name}");
    }
}

#[test]
fn profiles_are_explicit_and_offline_commands_ignore_them() {
    let dir = TempDir::new().unwrap();
    let home = dir.path();
    rejected(
        home,
        &[
            "backend",
            "add",
            "lab",
            "--postgres",
            "postgresql://user:secret@example.org/db",
        ],
        "without password",
    );
    assert!(!home.join("config.toml").exists());
    let added = ok(
        home,
        &[
            "backend",
            "add",
            "lab",
            "--postgres",
            "postgresql://user@example.org/db",
            "--password-env",
            "SIMPLEX_TEST_UNSET",
        ],
    );
    assert_eq!(added["default"], "local");
    ok(home, &["backend", "default", "lab"]);
    rejected(home, &["project", "create", "demo"], "SIMPLEX_TEST_UNSET");
    rejected(
        home,
        &["--backend", "no-such", "project", "create", "demo"],
        "unknown backend",
    );
    assert!(!home.join("simplex.sqlite").exists());
    ok(home, &["--backend", "local", "project", "create", "demo"]);
    fs::write(home.join("config.toml"), "broken [").unwrap();
    rejected(home, &["project", "show", "demo"], "invalid Simplex");
    assert!(ok(home, &["version"])["build"].is_string());
    let guide = client(home).arg("skill").output().unwrap();
    assert!(guide.status.success());
    let guide = String::from_utf8(guide.stdout).unwrap();
    assert!(guide.contains("simplex note") && !guide.contains("## Maintainer"));
}

#[test]
#[ignore = "requires disposable TLS PostgreSQL; run python tests/postgres.py"]
fn postgres_handoff() {
    let url = env::var("SIMPLEX_TEST_PG_URL").unwrap();
    let ca = env::var("SIMPLEX_TEST_CA").unwrap();
    let a = TempDir::new().unwrap();
    let b = TempDir::new().unwrap();
    for (home, name) in [(a.path(), "first"), (b.path(), "second")] {
        ok(
            home,
            &["backend", "add", name, "--postgres", &url, "--ca-cert", &ca],
        );
        ok(home, &["backend", "default", name]);
    }
    let [first, second] = race([a.path(), b.path()], &["migrate"]);
    assert_eq!(first, second);
    ok(a.path(), &["migrate"]);
    let bad = TempDir::new().unwrap();
    ok(
        bad.path(),
        &["backend", "add", "untrusted", "--postgres", &url],
    );
    rejected(
        bad.path(),
        &["--backend", "untrusted", "project", "show", "demo"],
        "cannot connect",
    );
    handoff(a.path(), b.path());
    late_challenge(a.path(), b.path());
    assert!(!b.path().join("simplex.sqlite").exists());
}
