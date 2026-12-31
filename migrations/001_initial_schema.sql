CREATE TABLE model_versions (
    id INTEGER PRIMARY KEY,
    model_name TEXT NOT NULL,
    version_label TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE (model_name, version_label)
);

CREATE TABLE analysis_batches (
    id TEXT PRIMARY KEY,
    owner_username TEXT NOT NULL,
    model_version_id INTEGER NOT NULL REFERENCES model_versions(id),
    status TEXT NOT NULL DEFAULT 'running'
        CHECK (status IN ('running', 'completed', 'partial', 'failed')),
    expected_count INTEGER NOT NULL CHECK (expected_count BETWEEN 1 AND 10),
    failure_count INTEGER NOT NULL DEFAULT 0 CHECK (failure_count BETWEEN 0 AND 10),
    started_at TEXT NOT NULL,
    finished_at TEXT
);

CREATE TABLE predictions (
    id INTEGER PRIMARY KEY,
    batch_id TEXT NOT NULL REFERENCES analysis_batches(id) ON DELETE CASCADE,
    item_index INTEGER NOT NULL CHECK (item_index BETWEEN 1 AND 10),
    predicted_grade INTEGER NOT NULL CHECK (predicted_grade BETWEEN 0 AND 4),
    probabilities_json TEXT NOT NULL,
    oa_probability REAL NOT NULL CHECK (oa_probability BETWEEN 0 AND 1),
    inverted INTEGER NOT NULL CHECK (inverted IN (0, 1)),
    created_at TEXT NOT NULL,
    UNIQUE (batch_id, item_index)
);
