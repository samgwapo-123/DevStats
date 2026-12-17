"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { loadComparison, type Comparison, type PublicSummary } from "@/lib/api";
import Search from "../Search";
import SiteHeader from "../SiteHeader";

function metrics(profile: PublicSummary) {
  return {
    Followers: profile.followers,
    "Public repositories": profile.repos.public,
    "Original repositories": profile.repos.non_fork,
    Stars: profile.totals.stars,
    Forks: profile.totals.forks,
    "Active in 30 days": profile.activity.active,
  };
}

function Results({ a, b }: { a: string; b: string }) {
  const [data, setData] = useState<Comparison>();
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    loadComparison(a, b, controller.signal).then(setData).catch(issue => {
      if (!controller.signal.aborted) setError(issue.message);
    });
    return () => controller.abort();
  }, [a, b]);

  if (!data) return <p role="status" className="panel empty-note">{error || "Loading profiles…"}</p>;
  const left = metrics(data.a);
  const right = metrics(data.b);
  return (
    <section className="panel">
      <div className="table-wrap">
        <table className="comparison">
          <thead><tr>
            <th scope="col">Public stats</th>
            {[data.a, data.b].map(({ login }, index) => (
              <th scope="col" key={index}><a href={`/u/${login}`}>@{login}</a></th>
            ))}
          </tr></thead>
          <tbody>{(Object.keys(left) as Array<keyof typeof left>).map(label => (
            <tr key={label}>
              <th scope="row">{label}</th>
              <td>{left[label].toLocaleString()}</td>
              <td>{right[label].toLocaleString()}</td>
            </tr>
          ))}</tbody>
        </table>
      </div>
      <p className="note">Stars, forks and activity exclude forked repositories.</p>
    </section>
  );
}

function Compare() {
  const params = useSearchParams();
  const a = params.get("a") || "";
  const b = params.get("b") || "";
  return (
    <div key={params.toString()}>
      <Search compare a={a} b={b} />
      {a && b && <Results a={a} b={b} />}
    </div>
  );
}

export default function ComparePage() {
  return (
    <>
      <SiteHeader active="compare" />
      <main className="dashboard-shell">
        <header className="page-heading">
          <p className="eyebrow">Compare</p>
          <h1>Compare GitHub profiles</h1>
          <p className="muted">See public repository, star, and activity totals side by side.</p>
        </header>
        <Suspense fallback={<p className="empty-note">Loading…</p>}><Compare /></Suspense>
      </main>
    </>
  );
}
