CREATE TABLE simplex_schema (
    version BIGINT PRIMARY KEY,
    checksum TEXT NOT NULL
);

CREATE TABLE simplex_project (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    last_event BIGINT NOT NULL DEFAULT 0
);

CREATE TABLE simplex_receipt (
    project_id TEXT NOT NULL REFERENCES simplex_project(id),
    id TEXT NOT NULL,
    event BIGINT NOT NULL,
    actor TEXT NOT NULL,
    request_id TEXT NOT NULL,
    run_id TEXT NOT NULL,
    client_build TEXT NOT NULL,
    received_at TEXT NOT NULL DEFAULT (CAST(CURRENT_TIMESTAMP AS TEXT)),
    finding TEXT NOT NULL,
    related_id TEXT,
    PRIMARY KEY (project_id, id),
    UNIQUE (project_id, event),
    UNIQUE (project_id, actor, request_id),
    FOREIGN KEY (project_id, related_id) REFERENCES simplex_receipt(project_id, id)
);
