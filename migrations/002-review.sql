ALTER TABLE simplex_receipt ADD COLUMN received_under BIGINT;

CREATE TABLE simplex_revision (
    project_id TEXT NOT NULL REFERENCES simplex_project(id),
    revision BIGINT NOT NULL CHECK (revision > 0),
    event BIGINT NOT NULL,
    actor TEXT NOT NULL,
    request_id TEXT NOT NULL,
    digest TEXT NOT NULL,
    change_json TEXT NOT NULL,
    PRIMARY KEY (project_id, revision),
    UNIQUE (project_id, event),
    UNIQUE (project_id, actor, request_id)
);

CREATE INDEX simplex_related ON simplex_receipt(project_id, related_id, event);

CREATE TABLE simplex_claim_input (
    project_id TEXT NOT NULL,
    claim_id TEXT NOT NULL,
    receipt_id TEXT NOT NULL,
    first_revision BIGINT NOT NULL,
    PRIMARY KEY (project_id, claim_id, receipt_id),
    FOREIGN KEY (project_id, receipt_id) REFERENCES simplex_receipt(project_id, id),
    FOREIGN KEY (project_id, first_revision) REFERENCES simplex_revision(project_id, revision)
);
