import { BrandMark } from "./Icons";
import ThemeToggle from "./ThemeToggle";

type Section = "dashboard" | "compare";

export default function SiteHeader({ active }: { active?: Section }) {
  return (
    <header className="site-header">
      <div className="site-header-inner">
        <a className="site-brand" href="/">
          <BrandMark className="brand-mark" />
          <span>DevStats</span>
        </a>
        <nav className="site-nav" aria-label="Primary">
          <a href="/dashboard" aria-current={active === "dashboard" ? "page" : undefined}>
            Dashboard
          </a>
          <a href="/compare" aria-current={active === "compare" ? "page" : undefined}>
            Compare
          </a>
        </nav>
        <div className="site-header-actions">
          <ThemeToggle />
        </div>
      </div>
    </header>
  );
}
