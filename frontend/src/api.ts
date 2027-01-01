export type ApiError = Error & { code?: string; status?: number };

export type Prediction = {
  probs: number[];
  oa_probability: number;
  grade: number;
  batch_id: string;
  inverted: boolean;
  original: string;
  heatmap: string;
};

export type HistoryBatch = {
  id: string;
  status: string;
  expected_count: number;
  failure_count: number;
  started_at: string;
  finished_at: string | null;
  model_name: string;
  version_label: string;
  succeeded: number;
  predictions: Array<{
    item_index: number;
    predicted_grade: number;
    probabilities: number[];
    oa_probability: number;
    inverted: number;
    created_at: string;
  }>;
};

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...init,
    credentials: 'same-origin',
    headers: init.body instanceof FormData
      ? init.headers
      : { 'Content-Type': 'application/json', ...init.headers },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(payload.detail ?? payload.error ?? `Request failed (${response.status})`) as ApiError;
    error.code = payload.code;
    error.status = response.status;
    throw error;
  }
  return payload as T;
}
