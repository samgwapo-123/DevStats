"use client";

import { useRouter } from "next/navigation";

export default function Search({ compare = false, a = "", b = "" }) {
  const router = useRouter();
  return (
    <form className="lookup" onSubmit={event => {
      event.preventDefault();
      const fields = new FormData(event.currentTarget);
      const first = String(fields.get("a"));
      const second = String(fields.get("b"));
      router.push(compare ? "/compare?" + new URLSearchParams({ a: first, b: second }) : "/u/" + first);
    }}>
      {(compare ? ["a", "b"] : ["a"]).map((name, index) => (
        <label key={name}>
          {compare ? "Developer " + (index + 1) : "GitHub username"}
          <input name={name} required maxLength={39} defaultValue={index ? b : a}
            pattern="[a-zA-Z0-9]+(-[a-zA-Z0-9]+)*" placeholder={index ? "octocat" : "samgwapo-123"}
            autoCapitalize="none" spellCheck={false} />
        </label>
      ))}
      <button className="button button-secondary">{compare ? "Compare" : "View profile"}</button>
    </form>
  );
}
