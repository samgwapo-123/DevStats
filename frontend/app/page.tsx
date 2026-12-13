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
        <a className="button" href="/api/auth/login">
          Sign in with GitHub
        </a>
        <p className="note">
          DevStats fetches your data through its API. Your GitHub token stays on the server.
        </p>
      </section>
    </main>
  );
}
