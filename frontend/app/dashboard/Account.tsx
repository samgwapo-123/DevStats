import { useState } from "react";
import { deleteAccount } from "@/lib/api";

export default function Account({ login }: { login: string }) {
  const [editing, setEditing] = useState(false);
  const [value, setValue] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function remove() {
    if (busy || value !== login) return;
    setBusy(true);
    try {
      await deleteAccount(value);
      window.location.replace("/");
    } catch (issue) {
      setError((issue as Error).message);
      setBusy(false);
    }
  }

  return (
    <section className="panel account">
      <h2>DevStats account</h2>
      <p>You can also revoke DevStats access in <a href="https://github.com/settings/apps/authorizations">GitHub settings</a>.</p>
      {!editing ? <button type="button" className="danger" onClick={() => setEditing(true)}>Delete account</button> :
        <>
          <p>This permanently deletes your DevStats profile, stored tokens and history across all devices.
            Your GitHub account, repositories and public GitHub data remain available.</p>
          <label>Type <strong>{login}</strong> to confirm
            <input value={value} onChange={event => setValue(event.target.value)} autoComplete="off" disabled={busy} />
          </label>
          {error && <p role="alert">{error}</p>}
          <button type="button" disabled={busy} className="sign-out" onClick={() => {
            setEditing(false); setValue(""); setError("");
          }}>Cancel</button>
          <button type="button" className="danger" disabled={value !== login || busy} onClick={remove}>
            {busy ? "Deleting…" : "Permanently delete DevStats account"}
          </button>
        </>}
    </section>
  );
}
