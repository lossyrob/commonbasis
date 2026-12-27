-- Independent of the project event stream. Old clients can still use schema 4.
CREATE TABLE simplex_activity_schema (
    version BIGINT PRIMARY KEY,
    checksum TEXT NOT NULL
);
CREATE TABLE simplex_activity_head (
    project_id TEXT PRIMARY KEY REFERENCES simplex_project(id),
    last_seq BIGINT NOT NULL,
    cleared_through BIGINT NOT NULL DEFAULT 0
);
CREATE TABLE simplex_activity (
    project_id TEXT NOT NULL REFERENCES simplex_project(id),
    seq BIGINT NOT NULL,
    attempt TEXT NOT NULL,
    session_label TEXT,
    operation_id TEXT,
    detail TEXT NOT NULL,
    PRIMARY KEY (project_id, seq),
    UNIQUE (project_id, attempt)
);
CREATE INDEX simplex_activity_session ON simplex_activity(project_id, session_label, seq);
CREATE INDEX simplex_activity_operation ON simplex_activity(project_id, operation_id, seq);
CREATE TABLE simplex_activity_ref (
    project_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    value TEXT NOT NULL,
    seq BIGINT NOT NULL,
    PRIMARY KEY (project_id, kind, value, seq),
    FOREIGN KEY (project_id, seq) REFERENCES simplex_activity(project_id, seq) ON DELETE CASCADE
);
CREATE INDEX simplex_activity_by_seq ON simplex_activity_ref(project_id, seq);
CREATE TABLE simplex_activity_statement (
    project_id TEXT NOT NULL,
    seq BIGINT NOT NULL,
    origin TEXT NOT NULL,
    target TEXT,
    detail TEXT NOT NULL,
    PRIMARY KEY (project_id, seq),
    FOREIGN KEY (project_id, origin) REFERENCES simplex_activity(project_id, attempt) ON DELETE CASCADE,
    FOREIGN KEY (project_id, target) REFERENCES simplex_activity(project_id, attempt) ON DELETE CASCADE
);
CREATE INDEX simplex_activity_origin ON simplex_activity_statement(project_id, origin, seq);
CREATE INDEX simplex_activity_target ON simplex_activity_statement(project_id, target, seq);
