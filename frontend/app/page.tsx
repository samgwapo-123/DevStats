export default function HomePage() {
  return (
    <main className="shell">
      <section className="card" aria-labelledby="page-title">
        <p className="eyebrow">DevStats · GitHub analytics</p>
        <h1 id="page-title">Your work, in view.</h1>
        <p className="intro">
          A clear dashboard for your repositories, languages, and development activity.
          Your GitHub data will be fetched and processed by the DevStats API.
        </p>
        <button className="button" type="button" disabled>
          Sign in with GitHub
        </button>
        <p className="note">
          Login is being wired up in a later Phase 1 step. DevStats never sends your GitHub token
          to the browser.
        </p>
      </section>
    </main>
  );
}
