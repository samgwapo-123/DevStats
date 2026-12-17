import type { Languages, PublicSummary } from "@/lib/api";
import { languageColor } from "@/lib/languageColors";
import { RepoIcon, StarIcon } from "./Icons";

type Props = {
  summary: Pick<PublicSummary, "top_repos">;
  languages: Languages | null | undefined;
};

export default function Highlights({ summary, languages }: Props) {
  const total = languages?.bytes.reduce((sum, item) => sum + item.bytes, 0) ?? 0;
  return (
    <div className="dashboard-columns">
      <section className="panel">
        <h2>Top repositories</h2>
        {summary.top_repos.length ? (
          <ul className="repo-list">
            {summary.top_repos.map((repo) => (
              <li key={repo.name}>
                <div className="repo-main">
                  <RepoIcon className="repo-icon" />
                  <div>
                    <strong>{repo.name}</strong>
                    <small>{repo.visibility} · {repo.language || "No primary language"}</small>
                  </div>
                </div>
                <span className="repo-stars"><StarIcon /> {repo.stars}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="empty-note">No repositories to show yet.</p>
        )}
      </section>
      <section className="panel">
        <h2>Languages</h2>
        {languages === undefined ? (
          <p role="status" className="empty-note">Loading languages…</p>
        ) : languages && total ? (
          <>
            <div className="language-bar" aria-hidden="true">
              {languages.bytes.map(({ language, bytes }, index) => (
                <span
                  key={language}
                  style={{ width: `${100 * bytes / total}%`, background: languageColor(language, index) }}
                />
              ))}
            </div>
            <ul className="language-list">
              {languages.bytes.map(({ language, bytes }, index) => (
                <li key={language}>
                  <span className="language-name">
                    <i className="lang-dot" style={{ background: languageColor(language, index) }} />
                    {language}
                  </span>
                  <strong>{(100 * bytes / total).toFixed(1)}%</strong>
                </li>
              ))}
            </ul>
          </>
        ) : (
          <p className="empty-note">No language data is available yet.</p>
        )}
      </section>
    </div>
  );
}
