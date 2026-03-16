import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { apiFetch } from "../lib/api";
import { setToken } from "../lib/auth";

export default function AdminLogin() {
  const nav = useNavigate();
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");

  async function submit(e: FormEvent) {
    e.preventDefault();
    setErr("");
    try {
      const out = await apiFetch<{ access_token: string }>("/auth/admin/login", {
        method: "POST",
        body: JSON.stringify({ phone, password }),
      });
      setToken("admin", out.access_token);
      nav("/admin/dashboard");
    } catch (ex: any) {
      setErr(ex?.message ?? "Login failed");
    }
  }

  return (
    <div className="card">
      <h2>Admin Login</h2>
      <form onSubmit={submit}>
        <label>Phone</label>
        <input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="+91..." />
        <label>Password</label>
        <input
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          type="password"
          placeholder="••••••••"
        />
        <div className="row" style={{ marginTop: 12 }}>
          <button type="submit">Login</button>
        </div>
        {err && <p className="muted">{err}</p>}
      </form>
      <p className="muted">
        Dev seed admin is controlled by <code>ADMIN_SEED_PHONE</code> / <code>ADMIN_SEED_PASSWORD</code>.
      </p>
    </div>
  );
}
