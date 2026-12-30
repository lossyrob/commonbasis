-- Optional projection only. Created by the explicit rebuild operation.
CREATE TABLE IF NOT EXISTS simplex_catalog_v1_head (
 project_id TEXT PRIMARY KEY REFERENCES simplex_project(id),
 covered BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS simplex_catalog_v1 (
 project_id TEXT NOT NULL REFERENCES simplex_project(id),
 term TEXT NOT NULL,
 event BIGINT NOT NULL,
 PRIMARY KEY (project_id,term,event)
);
