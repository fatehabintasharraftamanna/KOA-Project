CREATE INDEX idx_analysis_batches_owner_started
    ON analysis_batches (owner_username, started_at DESC);

CREATE INDEX idx_predictions_batch_grade
    ON predictions (batch_id, predicted_grade);
