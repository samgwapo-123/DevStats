"use client";

import { useEffect, useState } from "react";

import { loadDashboard, refreshDashboard, signOut, type DashboardData } from "@/lib/api";
import Highlights from "../Highlights";
import Activity from "./Activity";
import History from "./History";
import Account from "./Account";

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<{ message: string; status?: number; code?: string } | null>(null);
  const [loading, setLoading] = useState(true);

  const [logoutFailed, setLogoutFailed] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [remaining, setRemaining] = useState(0);
  const [notice, setNotice] = useState("");

  useEffect(() => {
    if (!remaining) return;
    const timer = window.setTimeout(() => setRemaining(remaining - 1), 1000);
    return () => window.clearTimeout(timer);
  }, [remaining]);

  async function refresh() {
    setRefreshing(true);
    setNotice("");
    setRemaining(60);
    try {
      setData(await refreshDashboard());
    } catch (cause) {
      const issue = cause as Error & { status?: number; code?: string; retryAfter?: number };
      if (issue.status === 401) {
        setData(null);
        setError(issue);
      } else if (issue.code === "refresh_too_soon") {
        setRemaining(issue.retryAfter || 60);
      } else {
        setNotice("Refresh failed. Showing the last available data. " + issue.message);
      }
    } finally {
      setRefreshing(false);
    }
  }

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
  return (
    <main className="dashboard-shell personal">
      <header className="dashboard-header">
        <div>
          <p className="eyebrow">DevStats · Your dashboard</p>
          <h1>{summary.name || summary.login}</h1>
          <p className="intro">{summary.followers} followers · <a href={`https://github.com/${summary.login}`} target="_blank" rel="noreferrer">@{summary.login}</a></p>
        </div>
        <div className="dashboard-actions">
          <a href={`/u/${summary.login}`}>Share my profile</a>
          <button type="button" className="sign-out" onClick={() => window.print()}>Print / Save as PDF</button>
          <button className="button button-secondary" type="button" onClick={refresh}
            disabled={refreshing || remaining > 0}>
            {refreshing ? "Refreshing…" : remaining ? "Refresh in " + remaining + "s" : "Refresh"}
          </button>
          <button className="sign-out" type="button" onClick={logout}>Sign out</button>
        </div>
      </header>

      <p className="report-note">Private report · Totals may include private activity.</p>
      <p className="updated" role="status">
        Last updated {new Date(summary.fetched_at).toLocaleString()}
        {summary.cached ? " · cached" : ""}
      </p>
      {notice && <p role="alert">{notice}</p>}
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

      <History capture={Boolean(data.contributions)} />
      <Activity data={data} key={summary.fetched_at} />
      <Highlights summary={summary} languages={languages} />

      <section className="panel repository-panel">
        <h2>Repositories</h2>
        <ul className="repo-list">{repositories.map((repo) => <li key={repo.id}><div><a href={repo.html_url} target="_blank" rel="noreferrer"><strong>{repo.full_name}</strong></a><small>{repo.private ? "Private" : "Public"} · {repo.language || "No primary language"}{repo.description ? ` · ${repo.description}` : ""}</small></div><span>★ {repo.stargazers_count}</span></li>)}</ul>
      </section>
      <Account login={summary.login} />
    </main>
  );
}
