// Details of the selected pipeline: risk explanation, duration chart,
// form to record a new run and run history.
import { useEffect, useState } from "react";
import { api } from "../api.js";
import { RiskBadge, formatDate } from "./PipelineTable.jsx";
import DurationChart from "./DurationChart.jsx";

export default function RunsPanel({ pipeline, onRunAdded, onError, onClose }) {
  const [runs, setRuns] = useState([]);
  const [form, setForm] = useState({ status: "success", duration_seconds: 60, rows_processed: 0 });

  async function loadRuns() {
    try {
      setRuns(await api.listRuns(pipeline.id));
    } catch (e) {
      onError(e.message);
    }
  }

  useEffect(() => {
    loadRuns();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pipeline.id]);

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      await api.createRun(pipeline.id, {
        status: form.status,
        duration_seconds: Number(form.duration_seconds),
        rows_processed: Number(form.rows_processed),
      });
      await loadRuns();
      await onRunAdded(); // refresh the risk scores
    } catch (e) {
      onError(e.message);
    }
  }

  return (
    <section className="card">
      <div className="card-header">
        <h2>{pipeline.name}</h2>
        <button className="secondary small" onClick={onClose}>✕</button>
      </div>
      <p className="muted">{pipeline.source} → {pipeline.target} · {pipeline.schedule} · {pipeline.owner}</p>

      {/* ---------- Why this score? ---------- */}
      <div className={`explain ${pipeline.risk.level}`}>
        <div className="explain-head">
          <span>Risk score</span>
          <RiskBadge risk={pipeline.risk} />
        </div>
        <ul>
          {pipeline.risk.reasons.map((reason) => <li key={reason}>{reason}</li>)}
        </ul>
        <small>Based on the last {pipeline.risk.runs_analyzed} runs</small>
      </div>

      <DurationChart runs={runs} />

      {/* ---------- Record a run ---------- */}
      <h3>Record a run</h3>
      <form className="run-form" onSubmit={handleSubmit}>
        <label>Status
          <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}>
            <option value="success">success</option>
            <option value="failed">failed</option>
          </select>
        </label>
        <label>Duration (s)
          <input type="number" min="0" value={form.duration_seconds}
                 onChange={(e) => setForm({ ...form, duration_seconds: e.target.value })} />
        </label>
        <label>Rows
          <input type="number" min="0" value={form.rows_processed}
                 onChange={(e) => setForm({ ...form, rows_processed: e.target.value })} />
        </label>
        <button type="submit">Add</button>
      </form>

      {/* ---------- History ---------- */}
      <h3>History ({runs.length})</h3>
      {runs.length === 0 ? (
        <p className="empty">No runs yet.</p>
      ) : (
        <div className="scroll">
          <table className="runs">
            <thead>
              <tr><th>Started at</th><th>Status</th><th>Duration</th><th>Rows</th></tr>
            </thead>
            <tbody>
              {runs.map((r) => (
                <tr key={r.id}>
                  <td>{formatDate(r.started_at)}</td>
                  <td><span className={`status ${r.status}`}>{r.status}</span></td>
                  <td>{r.duration_seconds} s</td>
                  <td>{r.rows_processed.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
