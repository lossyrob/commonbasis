CREATE TABLE simplex_evidence (
    project_id TEXT NOT NULL REFERENCES simplex_project(id),
    sha256 TEXT NOT NULL,
    content BYTEA NOT NULL,
    PRIMARY KEY (project_id, sha256)
);
