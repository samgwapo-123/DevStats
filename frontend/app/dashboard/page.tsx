"use client";

import { useEffect, useState } from "react";

import { loadDashboard, signOut, type DashboardData } from "@/lib/api";

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<{ message: string; status?: number; code?: string } | null>(null);
  const [loading, setLoading] = useState(true);

  const [logoutFailed, setLogoutFailed] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const result = await loadDashboard(controller.signal);
        if (!controller.signal.aborted) setData(result);
      } catch (cause) {
        if (controller.signal.aborted) return;
        const issue = cause as Error & { status?: number; code?: string };
        setError({ message: issue.message, status: issue.status, code: issue.code });
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }
    void load();
    return () => controller.abort();
  }, []);

  async function logout() {
    try {
      await signOut();
      window.location.replace("/");
    } catch {
      setLogoutFailed(true);
    }
  }

  if (loading) {
    return <main className="shell"><section className="card"><p className="eyebrow">Your dashboard</p><h1>Loading your GitHub data…</h1></section></main>;
  }

  if (error || !data) {
    const isReauth = error?.code === "reauth_required";
    const isSignedOut = error?.status === 401 && !isReauth;
    return (
      <main className="shell">
        <section className="card" aria-labelledby="dashboard-error-title">
          <p className="eyebrow">Your dashboard</p>
          <h1 id="dashboard-error-title">{isReauth ? "Reconnect GitHub" : isSignedOut ? "Sign in to continue" : "Dashboard unavailable"}</h1>
          <p className="intro">{isReauth ? "Your GitHub authorization needs to be renewed." : isSignedOut ? "Sign in with GitHub to see your own repository data." : error?.message}</p>
          <a className="button" href={isReauth || isSignedOut ? "/api/auth/login" : "/"}>{isReauth || isSignedOut ? "Sign in with GitHub" : "Back to DevStats"}</a>
        </section>
      </main>
    );
  }

  const { summary, repositories, languages } = data;
  const total = languages.bytes.reduce((sum, item) => sum + item.bytes, 0);
  return (
    <main className="dashboard-shell">
      <header className="dashboard-header">
        <div>
          <p className="eyebrow">DevStats · Your dashboard</p>
          <h1>{summary.name || summary.login}</h1>
          <p className="intro">{summary.followers} followers · <a href={`https://github.com/${summary.login}`} target="_blank" rel="noreferrer">@{summary.login}</a></p>
        </div>
        <button className="button button-secondary" type="button" onClick={logout}>Sign out</button>
      </header>

      {logoutFailed && <p role="alert">Sign out failed. Please try again.</p>}
      {summary.private_access !== "installed" && (
        <p className="access">
          {summary.private_access === "partial"
            ? "DevStats can read selected repositories."
            : "Install DevStats to include private repositories."}{" "}
          <a href="https://github.com/apps/devstats-analytics/installations/new">
            Choose repositories on GitHub
          </a>
        </p>
      )}

      <section className="stats-grid" aria-label="Account totals">
        <article className="stat-card"><span>Repositories</span><strong>{summary.repos.public + summary.repos.private}</strong><small>{summary.repos.public} public · {summary.repos.private} private</small></article>
        <article className="stat-card"><span>Stars</span><strong>{summary.totals.stars}</strong><small>Across non-fork repositories</small></article>
        <article className="stat-card"><span>Forks</span><strong>{summary.totals.forks}</strong><small>Across non-fork repositories</small></article>
        <article className="stat-card"><span>Recent activity</span><strong>{summary.activity.active + summary.activity.recent}</strong><small>{summary.activity.active} active · {summary.activity.recent} recent</small></article>
      </section>

      <div className="dashboard-columns">
        <section className="panel">
          <h2>Top repositories</h2>
          {summary.top_repos.length ? <ul className="repo-list">{summary.top_repos.map((repo) => <li key={repo.name}><div><strong>{repo.name}</strong><small>{repo.visibility} · {repo.language || "No primary language"}</small></div><span>★ {repo.stars}</span></li>)}</ul> : <p className="note">No repositories to show yet.</p>}
        </section>
        <section className="panel">
          <h2>Languages</h2>
          {total ? (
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

      <section className="panel repository-panel">
        <h2>Repositories</h2>
        <ul className="repo-list">{repositories.map((repo) => <li key={repo.id}><div><a href={repo.html_url} target="_blank" rel="noreferrer"><strong>{repo.full_name}</strong></a><small>{repo.private ? "Private" : "Public"} · {repo.language || "No primary language"}{repo.description ? ` · ${repo.description}` : ""}</small></div><span>★ {repo.stargazers_count}</span></li>)}</ul>
      </section>
      <p className="note">Updated {new Date(summary.fetched_at).toLocaleString()}{summary.cached ? " · cached" : ""}</p>
    </main>
  );
}
