"use client";

import { useRouter } from "next/navigation";

type Props = { compare?: boolean; a?: string; b?: string };

export default function Search({ compare = false, a = "", b = "" }: Props) {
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
            autoCapitalize="none" autoComplete="off" spellCheck={false} />
        </label>
      ))}
      <button className="btn btn-primary" type="submit">{compare ? "Compare" : "View profile"}</button>
    </form>
  );
}
