import { useEffect, useState } from "react";
import { api } from "./api.js";
import PipelineForm from "./components/PipelineForm.jsx";
import PipelineTable from "./components/PipelineTable.jsx";
import RunsPanel from "./components/RunsPanel.jsx";

const LEVELS = ["all", "high", "medium", "low", "unknown"];

export default function App() {
  const [pipelines, setPipelines] = useState([]);
  const [sortBy, setSortBy] = useState("risk");
  const [search, setSearch] = useState("");
  const [levelFilter, setLevelFilter] = useState("all");
  const [editing, setEditing] = useState(null);   // pipeline being edited
  const [selected, setSelected] = useState(null); // pipeline whose details are shown
  const [error, setError] = useState("");

  async function loadPipelines() {
    try {
      setError("");
      const data = await api.listPipelines(sortBy);
      setPipelines(data);
      // keep the selected pipeline up to date (new risk score)
      setSelected((current) => (current ? data.find((p) => p.id === current.id) || null : null));
    } catch (e) {
      setError(`Cannot load pipelines: ${e.message}`);
    }
  }

  useEffect(() => {
    loadPipelines();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sortBy]);

  async function handleSave(data) {
    try {
      setError("");
      if (editing) {
        await api.updatePipeline(editing.id, data);
        setEditing(null);
      } else {
        await api.createPipeline(data);
      }
      await loadPipelines();
      return true;
    } catch (e) {
      setError(e.message);
      return false;
    }
  }

  async function handleDelete(pipeline) {
    if (!window.confirm(`Delete "${pipeline.name}" and all its runs?`)) return;
    try {
      await api.deletePipeline(pipeline.id);
      if (selected?.id === pipeline.id) setSelected(null);
      if (editing?.id === pipeline.id) setEditing(null);
      await loadPipelines();
    } catch (e) {
      setError(e.message);
    }
  }

  // ---------- Filters (done in the browser) ----------
  const text = search.trim().toLowerCase();
  const visible = pipelines.filter((p) => {
    const matchesText = [p.name, p.source, p.target, p.owner].some((v) =>
      v.toLowerCase().includes(text)
    );
    const matchesLevel = levelFilter === "all" || p.risk.level === levelFilter;
    return matchesText && matchesLevel;
  });

  // ---------- KPIs ----------
  const count = (level) => pipelines.filter((p) => p.risk.level === level).length;
  const totalRuns = pipelines.reduce((sum, p) => sum + p.stats.total_runs, 0);
  const rated = pipelines.filter((p) => p.stats.success_rate !== null);
  const avgSuccess = rated.length
    ? Math.round(rated.reduce((sum, p) => sum + p.stats.success_rate, 0) / rated.length)
    : null;

  return (
    <div className="container">
      <header>
        <div>
          <h1>Pipeline Monitor</h1>
          <p className="subtitle">Track your data pipelines and spot the ones at risk</p>
        </div>
        <a className="docs-link" href="http://localhost:8000/docs" target="_blank" rel="noreferrer">
          API docs ↗
        </a>
      </header>

      <section className="stats">
        <div className="stat"><span>{pipelines.length}</span>Pipelines</div>
        <div className="stat"><span>{totalRuns}</span>Runs recorded</div>
        <div className="stat"><span>{avgSuccess === null ? "—" : `${avgSuccess}%`}</span>Avg success rate</div>
        <div className="stat high"><span>{count("high")}</span>High risk</div>
        <div className="stat medium"><span>{count("medium")}</span>Medium risk</div>
        <div className="stat low"><span>{count("low")}</span>Low risk</div>
      </section>

      {error && <div className="error">{error}</div>}

      <div className="layout">
        <section className="card">
          <div className="card-header">
            <h2>Pipelines</h2>
            <label className="inline">
              Sort by
              <select value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
                <option value="risk">Risk</option>
                <option value="name">Name</option>
              </select>
            </label>
          </div>

          <div className="toolbar">
            <input
              className="search"
              placeholder="Search name, source, target, owner…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <div className="chips">
              {LEVELS.map((level) => (
                <button
                  key={level}
                  className={`chip ${level} ${levelFilter === level ? "active" : ""}`}
                  onClick={() => setLevelFilter(level)}
                >
                  {level}
                </button>
              ))}
            </div>
          </div>

          <PipelineTable
            pipelines={visible}
            selectedId={selected?.id}
            onSelect={setSelected}
            onEdit={setEditing}
            onDelete={handleDelete}
          />
          <p className="hint">Click a pipeline to see why it has this score and its run history.</p>
        </section>

        <aside>
          {selected && (
            <RunsPanel
              pipeline={selected}
              onRunAdded={loadPipelines}
              onError={setError}
              onClose={() => setSelected(null)}
            />
          )}

          <section className="card">
            <h2>{editing ? `Edit "${editing.name}"` : "Add a pipeline"}</h2>
            <PipelineForm
              key={editing?.id ?? "new"}
              initial={editing}
              onSave={handleSave}
              onCancel={() => setEditing(null)}
            />
          </section>
        </aside>
      </div>
    </div>
  );
}
