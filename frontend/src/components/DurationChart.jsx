// Bar chart of run durations (oldest -> newest). Failed runs are shown in red.
// Drawn with plain SVG: no chart library needed.

export default function DurationChart({ runs }) {
  const data = [...runs].reverse().slice(-20); // API sends newest first
  if (data.length === 0) return null;

  const width = 340;
  const height = 140;
  const padding = { top: 10, bottom: 20, left: 36, right: 6 };
  const innerW = width - padding.left - padding.right;
  const innerH = height - padding.top - padding.bottom;
  const max = Math.max(...data.map((r) => r.duration_seconds), 1);
  const barW = innerW / data.length;
  const average = data.reduce((sum, r) => sum + r.duration_seconds, 0) / data.length;
  const avgY = padding.top + innerH - (average / max) * innerH;

  return (
    <div className="chart">
      <div className="chart-title">Run duration (seconds) — last {data.length} runs</div>
      <svg viewBox={`0 0 ${width} ${height}`} width="100%" role="img">
        {/* y axis labels */}
        <text x={padding.left - 6} y={padding.top + 8} textAnchor="end" className="axis">{max}</text>
        <text x={padding.left - 6} y={padding.top + innerH} textAnchor="end" className="axis">0</text>
        <line x1={padding.left} x2={width - padding.right}
              y1={padding.top + innerH} y2={padding.top + innerH} className="baseline" />

        {data.map((r, i) => {
          const h = Math.max((r.duration_seconds / max) * innerH, 2);
          return (
            <rect
              key={r.id}
              x={padding.left + i * barW + barW * 0.15}
              y={padding.top + innerH - h}
              width={barW * 0.7}
              height={h}
              rx="2"
              className={r.status === "failed" ? "bar failed" : "bar"}
            >
              <title>{`${r.status} · ${r.duration_seconds}s`}</title>
            </rect>
          );
        })}

        {/* average line */}
        <line x1={padding.left} x2={width - padding.right} y1={avgY} y2={avgY} className="avg" />
        <text x={width - padding.right} y={avgY - 4} textAnchor="end" className="axis">
          avg {Math.round(average)}s
        </text>
      </svg>
      <div className="legend">
        <span><i className="dot ok" /> success</span>
        <span><i className="dot ko" /> failed</span>
        <span><i className="dash" /> average</span>
      </div>
    </div>
  );
}
