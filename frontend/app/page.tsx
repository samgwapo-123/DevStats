import Avatar from "./Avatar";
import { BrandMark, RepoIcon, StarIcon } from "./Icons";
import Search from "./Search";
import SiteHeader from "./SiteHeader";

// Deterministic sample cells for the dashboard preview (24 weeks x 7 days).
const PREVIEW_LEVELS = [
  0, 0, 1, 0, 2, 0, 0, 0, 1, 2, 1, 3, 0, 0, 1, 0, 2, 3, 4, 1, 0, 0, 2, 1,
  3, 2, 0, 0, 1, 0, 2, 1, 3, 4, 3, 1, 0, 0, 1, 2, 0, 0, 2, 3, 1, 0, 1, 0,
  0, 1, 0, 2, 1, 4, 2, 0, 2, 3, 1, 0, 0, 1, 2, 2, 3, 0, 0, 0, 1, 1, 2, 3,
  4, 1, 0, 0, 2, 0, 1, 0, 3, 2, 1, 0, 0, 1, 2, 3, 1, 0, 0, 2, 1, 3, 4, 2,
  0, 0, 1, 0, 2, 1, 0, 0, 1, 2, 3, 1, 0, 0, 1, 3, 2, 4, 1, 0, 0, 2, 1, 0,
  1, 0, 2, 3, 1, 0, 0, 1, 2, 2, 4, 3, 0, 0, 1, 0, 2, 1, 3, 0, 0, 1, 1, 2,
  0, 0, 1, 3, 2, 1, 0, 0, 2, 4, 2, 1, 0, 0, 1, 0, 2, 3, 1, 0, 0, 1, 2, 1,
];

const PREVIEW_LANGUAGES = [
  { name: "TypeScript", share: 46, color: "#3178c6" },
  { name: "Python", share: 24, color: "#3572A5" },
  { name: "CSS", share: 18, color: "#563d7c" },
  { name: "Shell", share: 12, color: "#89e051" },
];

export default function HomePage() {
  return (
    <>
      <SiteHeader />
      <main>
        <section className="landing-hero" aria-labelledby="page-title">
          <div className="hero-copy">
            <p className="eyebrow">GitHub analytics</p>
            <h1 id="page-title">Your work, in view.</h1>
            <p className="intro">
              A clear dashboard for your repositories, languages, and development activity.
            </p>
            <div className="hero-actions">
              <a className="btn btn-primary btn-lg" href="/api/auth/login">
                Sign in with GitHub
              </a>
              <a className="btn-link" href="#explore">
                Explore public profiles
              </a>
            </div>
            <p className="note">Your GitHub token stays on the server.</p>
          </div>

          <figure className="hero-visual">
            <div className="preview" aria-hidden="true">
              <div className="preview-header">
                <BrandMark className="brand-mark" />
                <span>DevStats</span>
                <span className="preview-sep">/</span>
                <span>Dashboard</span>
              </div>
              <div className="preview-body">
                <div className="preview-profile">
                  <Avatar name="Sam Gwapo" size="md" />
                  <div>
                    <div className="preview-name">samgwapo-123</div>
                    <div className="preview-handle">Trusted private access · 4 public repositories</div>
                  </div>
                </div>
                <div className="preview-stats">
                  <div className="preview-stat"><span>Repositories</span><strong>42</strong></div>
                  <div className="preview-stat"><span>Stars</span><strong>318</strong></div>
                  <div className="preview-stat"><span>Forks</span><strong>64</strong></div>
                </div>
                <p className="preview-section-title">Contributions in the last 24 weeks</p>
                <div className="preview-heatmap">
                  {PREVIEW_LEVELS.map((level, index) => (
                    <span key={index} className={`preview-cell heat-${level}`} />
                  ))}
                </div>
                <p className="preview-section-title">Languages</p>
                <div className="preview-langs">
                  {PREVIEW_LANGUAGES.map((language) => (
                    <span key={language.name} style={{ width: `${language.share}%`, background: language.color }} />
                  ))}
                </div>
                <ul className="preview-lang-list">
                  {PREVIEW_LANGUAGES.map((language) => (
                    <li key={language.name}>
                      <i className="lang-dot" style={{ background: language.color }} />
                      {language.name} {language.share}%
                    </li>
                  ))}
                </ul>
                <div className="preview-repo">
                  <span className="preview-repo-name">
                    <RepoIcon className="repo-icon" />
                    samgwapo-123/devstats
                  </span>
                  <span className="preview-repo-stars"><StarIcon /> 128</span>
                </div>
              </div>
            </div>
            <figcaption className="preview-caption">Dashboard preview · sample data</figcaption>
          </figure>
        </section>

        <section className="feature-strip" aria-label="What DevStats shows">
          <div className="feature-strip-inner">
            <div className="feature-item">
              <h2>Repositories and stars</h2>
              <p>Public repositories, plus connected private ones when you install the GitHub App.</p>
            </div>
            <div className="feature-item">
              <h2>Language breakdown</h2>
              <p>How your code is spread across languages, measured by bytes and excluding forks.</p>
            </div>
            <div className="feature-item">
              <h2>Daily activity</h2>
              <p>A contribution calendar, monthly totals, and an account history that fills in over time.</p>
            </div>
          </div>
        </section>

        <section className="explore-section" id="explore" aria-labelledby="explore-title">
          <div className="explore-panel">
            <h2 id="explore-title">Explore public profiles</h2>
            <p>View any GitHub user’s public repositories, languages, and contribution activity.</p>
            <Search />
            <a className="compare-link" href="/compare">Compare two developers →</a>
          </div>
        </section>
      </main>
    </>
  );
}
