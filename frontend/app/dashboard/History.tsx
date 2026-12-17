import { useEffect, useState } from "react";
import { loadHistory, type Snapshot } from "@/lib/api";

const metrics = [
  ["total_stars", "Stars"],
  ["followers", "Followers"],
  ["contributions_year", "Contributions in the past year"],
] as const;

function Trend({ rows, metric, label }: {
  rows: Snapshot[];
  metric: typeof metrics[number][0];
  label: string;
}) {
  const values = rows.map(row => row[metric]);
  const low = Math.min(...values);
  const high = Math.max(...values);
  const start = Date.parse(rows[0].day);
  const duration = Date.parse(rows[rows.length - 1].day) - start;
  const points = rows.map((row, i) => ({
    x: duration ? 6 + 288 * (Date.parse(row.day) - start) / duration : 150,
    y: high === low ? 36 : 66 - 60 * (values[i] - low) / (high - low),
  }));
  const latest = values[values.length - 1];
  const change = latest - values[0];
  return (
    <article>
      <h3>{label}</h3>
      <strong>{latest.toLocaleString()}</strong>{" "}
      {duration > 0 && <small>{change > 0 ? "+" : ""}{change.toLocaleString()} since {rows[0].day}</small>}
      <svg viewBox="0 0 300 72" role="img" aria-label={label + " from " + values[0] + " to " + latest}>
        <polyline points={points.map(p => p.x + "," + p.y).join(" ")} fill="none" stroke="currentColor" strokeWidth="2" />
        {points.map(({ x, y }, i) => (
          <circle key={rows[i].day} cx={x} cy={y} r={rows.length > 60 ? 2 : 4} fill="currentColor">
            <title>{rows[i].day} · {values[i]}</title>
          </circle>
        ))}
      </svg>
    </article>
  );
}

export default function History({ capture }: { capture: boolean }) {
  const [rows, setRows] = useState<Snapshot[]>();
  const [message, setMessage] = useState("Loading history…");
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    setMessage("Loading history…");
    loadHistory(controller.signal, capture).then(result => {
      if (controller.signal.aborted) return;
      setRows(result.rows);
      setMessage(result.delayed ? "Today’s snapshot could not be saved." : "");
    }).catch(() => {
      if (!controller.signal.aborted) setMessage("History is unavailable.");
    });
    return () => controller.abort();
  }, [attempt, capture]);

  return (
    <section className="panel history" aria-label="Account history">
      <h2>Account history</h2>
      {message && <p className="history-status" role="status">{message} {message !== "Loading history…" &&
        <button type="button" className="btn-link" onClick={() => setAttempt(n => n + 1)}>Retry</button>}</p>}
      {rows && rows.length === 0 && <p className="empty-note">Your first daily snapshot will appear here.</p>}
      {rows && rows.length > 0 && <>
        <small>{rows[0].day} – {rows[rows.length - 1].day} · One snapshot per day (UTC)
          {rows.length === 1 && " · Trends appear after your second snapshot."}
          {rows.length > 1 && rows.length < 7 &&
            ` · ${rows.length} daily snapshots so far — trends fill in as more days are recorded.`}</small>
        <div className="trends">
          {metrics.map(([metric, label]) => <Trend key={metric} rows={rows} metric={metric} label={label} />)}
        </div>
        <details>
          <summary>View daily values</summary>
          <table className="comparison">
            <thead><tr><th>Date (UTC)</th><th>Stars</th><th>Followers</th><th>Yearly contributions</th></tr></thead>
            <tbody>{rows.slice().reverse().map(row =>
              <tr key={row.day}><th scope="row">{row.day}</th>{metrics.map(([key]) => <td key={key}>{row[key]}</td>)}</tr>
            )}</tbody>
          </table>
        </details>
      </>}
    </section>
  );
}
