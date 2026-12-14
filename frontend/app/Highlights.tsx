import type { Languages, PublicSummary } from "@/lib/api";

type Props = {
  summary: Pick<PublicSummary, "top_repos">;
  languages: Languages | null | undefined;
};

export default function Highlights({ summary, languages }: Props) {
  const total = languages?.bytes.reduce((sum, item) => sum + item.bytes, 0);
  return (
    <div className="dashboard-columns">
      <section className="panel">
        <h2>Top repositories</h2>
        {summary.top_repos.length ? <ul className="repo-list">{summary.top_repos.map((repo) => <li key={repo.name}><div><strong>{repo.name}</strong><small>{repo.visibility} · {repo.language || "No primary language"}</small></div><span>★ {repo.stars}</span></li>)}</ul> : <p className="note">No repositories to show yet.</p>}
      </section>
      <section className="panel">
        <h2>Languages</h2>
        {languages === undefined ? <p role="status">Loading languages...</p> : languages && total ? (
          <ul className="language-list">
            {languages.bytes.map(({ language, bytes }) => (
              <li key={language}>
                <span>{language}</span>
                <progress aria-label={language} value={bytes} max={total} />
                <strong>{(100 * bytes / total).toFixed(1)}%</strong>
              </li>
            ))}
          </ul>
        ) : <p className="note">No language data is available yet.</p>}
      </section>
    </div>
  );
}
