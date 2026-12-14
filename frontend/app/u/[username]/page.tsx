"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { loadCharts, loadProfile, type PublicSummary } from "@/lib/api";
import Activity from "../../dashboard/Activity";
import Highlights from "../../Highlights";
import Search from "../../Search";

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
    <main className="dashboard-shell">
      <a className="eyebrow" href="/">DevStats</a> · Public profile
      {!summary ? (
        <>
          <h1>@{login}</h1>
          <p role="status">{error || "Loading public profile…"}</p>
          {error && <Search />}
        </>
      ) : (
        <>
          <header className="dashboard-header">
            <div>
              <h1>{summary.name || summary.login}</h1>
              <a href={`https://github.com/${summary.login}`}>@{summary.login}</a>
              {summary.account_created && <> · Joined {summary.account_created.slice(0, 4)}</>}
            </div>
            <a className="button" href={`/compare?a=${summary.login}`}>Compare profiles</a>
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
          {charts ? <Activity data={{ summary, contributions: charts[1] }} /> : <p role="status">Loading activity…</p>}
          <h2>Find another developer</h2>
          <Search />
        </>
      )}
    </main>
  );
}
