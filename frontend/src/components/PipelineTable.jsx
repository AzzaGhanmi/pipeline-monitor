// Table listing the pipelines with their last run, success rate and risk score.

export function RiskBadge({ risk }) {
  return (
    <span className={`badge ${risk.level}`} title={risk.reasons?.join("\n")}>
      {risk.score} · {risk.level}
    </span>
  );
}

// API dates are UTC without timezone: add "Z" so the browser converts them to local time
export function formatDate(value) {
  if (!value) return "—";
  return new Date(value + "Z").toLocaleString([], {
    day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit",
  });
}

function SuccessBar({ rate }) {
  if (rate === null || rate === undefined) return <span className="muted">—</span>;
  const level = rate >= 90 ? "low" : rate >= 60 ? "medium" : "high";
  return (
    <div className="success">
      <div className="track"><div className={`fill ${level}`} style={{ width: `${rate}%` }} /></div>
      <span>{Math.round(rate)}%</span>
    </div>
  );
}

export default function PipelineTable({ pipelines, selectedId, onSelect, onEdit, onDelete }) {
  if (pipelines.length === 0) {
    return <p className="empty">No pipeline matches. Add one or change the filters.</p>;
  }

  return (
    <table>
      <thead>
        <tr>
          <th>Pipeline</th>
          <th>Source → Target</th>
          <th>Last run</th>
          <th>Success</th>
          <th>Risk</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {pipelines.map((p) => (
          <tr
            key={p.id}
            className={p.id === selectedId ? "selected" : ""}
            onClick={() => onSelect(p)}
          >
            <td>
              <div className="name">{p.name}</div>
              <div className="muted small">{p.schedule} · {p.owner}</div>
            </td>
            <td>{p.source} → {p.target}</td>
            <td>
              {p.stats.last_status ? (
                <>
                  <span className={`dot ${p.stats.last_status === "success" ? "ok" : "ko"}`} />
                  {formatDate(p.stats.last_run_at)}
                </>
              ) : (
                <span className="muted">never run</span>
              )}
            </td>
            <td><SuccessBar rate={p.stats.success_rate} /></td>
            <td><RiskBadge risk={p.risk} /></td>
            <td className="actions" onClick={(e) => e.stopPropagation()}>
              <button className="secondary small" onClick={() => onEdit(p)}>Edit</button>
              <button className="danger small" onClick={() => onDelete(p)}>Delete</button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
