import Search from "./Search";

export default function HomePage() {
  return (
    <main className="shell">
      <section className="card" aria-labelledby="page-title">
        <p className="eyebrow">DevStats · GitHub analytics</p>
        <h1 id="page-title">Your work, in view.</h1>
        <p className="intro">
          A clear dashboard for your repositories, languages, and development activity.
        </p>
        <a className="button" href="/api/auth/login">
          Sign in with GitHub
        </a>
        <p className="note">
          Your GitHub token stays on the server.
        </p>
        <hr />
        <h2>Explore public profiles</h2>
        <Search />
        <a href="/compare">Compare two developers →</a>
      </section>
    </main>
  );
}
