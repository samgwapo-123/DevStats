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

type Languages = { bytes: Array<{ language: string; bytes: number }> };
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
