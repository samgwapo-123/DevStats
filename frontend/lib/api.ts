type Summary = {
  login: string;
  name: string | null;
  private_access: "partial" | "installed" | "not_installed";
  followers: number;
  repos: { public: number; private: number; non_fork: number };
  totals: { stars: number; forks: number };
  top_repos: Array<{ name: string; stars: number; forks: number; language: string | null; visibility: string }>;
  activity: { active: number; recent: number; stale: number };
  fetched_at: string;
  cached: boolean;
};

type Repository = {
  id: number;
  full_name: string;
  description: string | null;
  private: boolean;
  html_url: string;
  language: string | null;
  stargazers_count: number;
};

export type Languages = { bytes: Array<{ language: string; bytes: number }> };
export type Contributions = {
  total: number;
  restricted: number;
  days: Array<{ day: string; count: number }>;
  monthly: Record<string, number>;
  fetched_at: string;
};

export type DashboardData = {
  summary: Summary;
  repositories: Repository[];
  languages: Languages;
  contributions: Contributions | null;
};

export type PublicSummary = Omit<Summary, "private_access" | "repos"> & {
  repos: { public: number; non_fork: number };
  account_created: string | null;
};
export type PublicCalendar = Omit<Contributions, "restricted">;
export type Comparison = { a: PublicSummary; b: PublicSummary };

async function publicGet<T>(path: string, signal: AbortSignal) {
  const response = await fetch("/api/" + path, { credentials: "omit", signal });
  if (response.status === 422) throw new Error("Enter a valid GitHub username.");
  return readResponse<T>(response);
}

export function loadComparison(a: string, b: string, signal: AbortSignal) {
  return publicGet<Comparison>("compare?" + new URLSearchParams({ a, b }), signal);
}

export function loadProfile(login: string, signal: AbortSignal) {
  const base = "public/" + encodeURIComponent(login) + "/";
  return publicGet<PublicSummary>(base + "summary", signal);
}

export function loadCharts(login: string, signal: AbortSignal) {
  const base = "public/" + encodeURIComponent(login) + "/";
  return Promise.all([
    publicGet<Languages>(base + "languages", signal).catch(() => null),
    publicGet<PublicCalendar>(base + "contributions", signal).catch(() => null),
  ]);
}

async function readResponse<T>(response: Response): Promise<T> {
  if (response.status === 204) return undefined as T;
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = body?.error ?? body?.detail;
    const message = typeof detail === "string" ? detail : detail?.message;
    throw Object.assign(new Error(message || "Could not load your GitHub data."), {
      status: response.status,
      code: detail?.code,
      retryAfter: Number(response.headers.get("Retry-After")),
    });
  }
  return body as T;
}

export async function loadDashboard(signal: AbortSignal): Promise<DashboardData> {
  const options = { signal, cache: "no-store" as const };
  // Summary populates the shared repository cache on a cold visit.
  const summary = await readResponse<Summary>(await fetch("/api/me/summary", options));
  const [repositories, languages, contributions] = await Promise.all([
    fetch("/api/me/repos", options).then(readResponse<Repository[]>),
    fetch("/api/me/languages", options).then(readResponse<Languages>),
    fetch("/api/me/contributions", options).then(readResponse<Contributions>).catch(issue => {
      if (issue.status === 401 || signal.aborted) throw issue;
      return null;
    }),
  ]);
  return { summary, repositories, languages, contributions };
}

export async function refreshDashboard(): Promise<DashboardData> {
  return readResponse<DashboardData>(await fetch("/api/me/refresh", { method: "POST" }));
}

export async function signOut(): Promise<void> {
  await readResponse<void>(await fetch("/api/auth/logout", { method: "POST" }));
}

export type Snapshot = {
  day: string;
  total_stars: number;
  followers: number;
  contributions_year: number;
};

export async function loadHistory(signal: AbortSignal, capture: boolean) {
  const url = "/api/me/snapshots";
  let delayed = false;
  if (capture) {
    try {
      await readResponse<void>(await fetch(url, { method: "POST", signal }));
    } catch (error) {
      if (signal.aborted) throw error;
      delayed = true;
    }
  }
  const rows = await readResponse<Snapshot[]>(await fetch(url, { cache: "no-store", signal }));
  return { rows, delayed };
}

export async function deleteAccount(login: string) {
  await readResponse<void>(await fetch("/api/me/account", {
    method: "DELETE",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ login }),
  }));
}
