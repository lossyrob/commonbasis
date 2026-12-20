CREATE TABLE simplex_claim_part (
    project_id TEXT NOT NULL,
    claim_id TEXT NOT NULL,
    revision BIGINT NOT NULL,
    receipt_id TEXT NOT NULL,
    part TEXT NOT NULL,
    PRIMARY KEY (project_id, claim_id, revision, receipt_id),
    FOREIGN KEY (project_id, receipt_id) REFERENCES simplex_receipt(project_id, id),
    FOREIGN KEY (project_id, revision) REFERENCES simplex_revision(project_id, revision)
);
