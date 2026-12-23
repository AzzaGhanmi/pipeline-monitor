// All calls to the backend REST API go through this file.
// "/api" is forwarded to the FastAPI backend (by Nginx in Docker, by Vite in dev).

const BASE_URL = "/api";

async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = typeof body.detail === "string" ? body.detail : "Invalid data";
    throw new Error(`${response.status} - ${detail}`);
  }
  return response.status === 204 ? null : response.json();
}

export const api = {
  listPipelines: (sortBy = "risk") => request(`/pipelines?sort_by=${sortBy}`),
  createPipeline: (data) => request("/pipelines", { method: "POST", body: JSON.stringify(data) }),
  updatePipeline: (id, data) =>
    request(`/pipelines/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deletePipeline: (id) => request(`/pipelines/${id}`, { method: "DELETE" }),
  listRuns: (id) => request(`/pipelines/${id}/runs`),
  createRun: (id, data) =>
    request(`/pipelines/${id}/runs`, { method: "POST", body: JSON.stringify(data) }),
};
