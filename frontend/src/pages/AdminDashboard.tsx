import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiFetch } from "../lib/api";
import { clearToken, getToken } from "../lib/auth";

type Driver = {
  id: number;
  name: string;
  phone: string;
  is_online: boolean;
  is_available: boolean;
  current_lat: number | null;
  current_lng: number | null;
};

export default function AdminDashboard() {
  const nav = useNavigate();
  const token = useMemo(() => getToken("admin"), []);
  const [drivers, setDrivers] = useState<Driver[]>([]);
  const [bookings, setBookings] = useState<any[]>([]);
  const [newDriver, setNewDriver] = useState({ name: "", phone: "", password: "", vehicle_number: "" });
  const [err, setErr] = useState("");

  async function refresh() {
    setErr("");
    const [ds, bs] = await Promise.all([
      apiFetch<Driver[]>("/admin/drivers", { token }),
      apiFetch<any[]>("/admin/bookings", { token }),
    ]);
    setDrivers(ds);
    setBookings(bs);
  }

  useEffect(() => {
    if (!token) return nav("/admin");
    refresh().catch((e) => setErr(e.message));
  }, [nav, token]);

  async function createDriver() {
    setErr("");
    await apiFetch<Driver>("/admin/drivers", {
      method: "POST",
      token,
      body: JSON.stringify({
        name: newDriver.name,
        phone: newDriver.phone,
        password: newDriver.password,
        vehicle_number: newDriver.vehicle_number || null,
      }),
    });
    setNewDriver({ name: "", phone: "", password: "", vehicle_number: "" });
    await refresh();
  }

  function logout() {
    clearToken("admin");
    nav("/admin");
  }

  return (
    <div className="card">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h2>Admin Dashboard</h2>
        <button className="secondary" onClick={logout}>
          Logout
        </button>
      </div>

      {err && <p className="muted">{err}</p>}

      <div className="card">
        <h3>Create Driver</h3>
        <label>Name</label>
        <input value={newDriver.name} onChange={(e) => setNewDriver({ ...newDriver, name: e.target.value })} />
        <label>Phone</label>
        <input value={newDriver.phone} onChange={(e) => setNewDriver({ ...newDriver, phone: e.target.value })} />
        <label>Password</label>
        <input
          type="password"
          value={newDriver.password}
          onChange={(e) => setNewDriver({ ...newDriver, password: e.target.value })}
        />
        <label>Vehicle No (optional)</label>
        <input
          value={newDriver.vehicle_number}
          onChange={(e) => setNewDriver({ ...newDriver, vehicle_number: e.target.value })}
        />
        <div className="row" style={{ marginTop: 12 }}>
          <button onClick={createDriver} disabled={!newDriver.name || !newDriver.phone || !newDriver.password}>
            Create
          </button>
          <button className="secondary" onClick={refresh}>
            Refresh
          </button>
        </div>
      </div>

      <div className="card">
        <h3>Drivers</h3>
        <div className="muted">{drivers.length} total</div>
        <ul>
          {drivers.map((d) => (
            <li key={d.id}>
              #{d.id} {d.name} ({d.phone}) — {d.is_online ? "Online" : "Offline"},{" "}
              {d.is_available ? "Available" : "Busy"}
            </li>
          ))}
        </ul>
      </div>

      <div className="card">
        <h3>Bookings</h3>
        <div className="muted">{bookings.length} total</div>
        <ul>
          {bookings.slice(0, 25).map((b) => (
            <li key={b.id}>
              #{b.id} {b.status} — {b.pickup_text} → {b.drop_text} (driver: {b.driver_id ?? "TBD"})
            </li>
          ))}
        </ul>
        {bookings.length > 25 && <div className="muted">Showing latest 25</div>}
      </div>
    </div>
  );
}

