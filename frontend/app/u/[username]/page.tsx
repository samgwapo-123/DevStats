"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { loadCharts, loadProfile, type PublicSummary } from "@/lib/api";
import Activity from "../../dashboard/Activity";
import Avatar from "../../Avatar";
import Highlights from "../../Highlights";
import Search from "../../Search";
import SiteHeader from "../../SiteHeader";

export default function PublicPage() {
  const { username } = useParams<{ username: string }>();
  return <Profile key={username} login={username} />;
}

function Profile({ login }: { login: string }) {
  const [summary, setSummary] = useState<PublicSummary>();
  const [charts, setCharts] = useState<Awaited<ReturnType<typeof loadCharts>>>();
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    async function load() {
      try {
        const result = await loadProfile(login, signal);
        if (signal.aborted) return;
        setSummary(result);
        const details = await loadCharts(login, signal);
        if (!signal.aborted) setCharts(details);
      } catch (issue) {
        if (!signal.aborted) setError((issue as Error).message);
      }
    }
    void load();
    return () => controller.abort();
  }, [login]);

  return (
    <>
      <SiteHeader />
      <main className="dashboard-shell">
        {!summary ? (
          <>
            <header className="profile-header">
              <div className="profile-identity">
                <Avatar name={login} size="lg" />
                <div>
                  <p className="eyebrow">Public profile</p>
                  <h1>@{login}</h1>
                </div>
              </div>
            </header>
            <p className="updated" role="status">{error || "Loading public profile…"}</p>
            {error && (
              <section className="panel">
                <h2>Find another developer</h2>
                <Search />
              </section>
            )}
          </>
        ) : (
          <>
            <header className="profile-header">
              <div className="profile-identity">
                <Avatar name={summary.name || summary.login} size="lg" />
                <div>
                  <p className="eyebrow">Public profile</p>
                  <h1>{summary.name || summary.login}</h1>
                  <p className="profile-meta">
                    <a href={`https://github.com/${summary.login}`} target="_blank" rel="noreferrer">@{summary.login}</a>
                    {summary.account_created && <> · Joined {summary.account_created.slice(0, 4)}</>}
                  </p>
                </div>
              </div>
              <div className="dashboard-actions">
                <a className="btn btn-primary" href={`/compare?a=${summary.login}`}>Compare profiles</a>
              </div>
            </header>
            <section className="stats-grid" aria-label="Public totals">
              {Object.entries({
                Followers: summary.followers, "Public repositories": summary.repos.public,
                Stars: summary.totals.stars, Forks: summary.totals.forks,
              }).map(([label, count]) => (
                <article className="stat-card" key={label}><span>{label}</span><strong>{count.toLocaleString()}</strong></article>
              ))}
            </section>
            <p className="updated">Updated {new Date(summary.fetched_at).toLocaleString()} · Stars, forks and languages exclude forked repositories.</p>
            <Highlights summary={summary} languages={charts?.[0]} />
            {charts ? <Activity data={{ summary, contributions: charts[1] }} /> : <p role="status" className="panel empty-note">Loading activity…</p>}
            <section className="panel find-panel">
              <h2>Find another developer</h2>
              <Search />
            </section>
          </>
        )}
      </main>
    </>
  );
}
