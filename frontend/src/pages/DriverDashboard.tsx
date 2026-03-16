import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiFetch } from "../lib/api";
import { clearToken, getToken } from "../lib/auth";
import { wsUrl } from "../lib/ws";

type Driver = {
  id: number;
  name: string;
  phone: string;
  is_online: boolean;
  is_available: boolean;
  current_lat: number | null;
  current_lng: number | null;
};

type BookingOfferMsg = {
  type: "booking_offer";
  booking: {
    id: number;
    pickup_text: string;
    drop_text: string;
    pickup_time: string;
    distance_km?: number | null;
    eta_min?: number | null;
    fare_estimated?: number | null;
  };
};

type Booking = {
  id: number;
  status: string;
  pickup_text: string;
  drop_text: string;
  fare_estimated: number | null;
  fare_final: number | null;
  eta_min: number | null;
};

export default function DriverDashboard() {
  const nav = useNavigate();
  const token = useMemo(() => getToken("driver"), []);
  const [driver, setDriver] = useState<Driver | null>(null);
  const [offer, setOffer] = useState<BookingOfferMsg["booking"] | null>(null);
  const [active, setActive] = useState<Booking | null>(null);
  const [earnings, setEarnings] = useState<number>(0);
  const [log, setLog] = useState<string[]>([]);

  useEffect(() => {
    (async () => {
      if (!token) return nav("/driver");
      const me = await apiFetch<Driver>("/drivers/me", { token });
      setDriver(me);
    })().catch((e) => setLog((x) => [`Error: ${e.message}`, ...x]));
  }, [nav, token]);

  useEffect(() => {
    if (!driver) return;
    const ws = new WebSocket(wsUrl(`/ws/drivers/${driver.id}`));
    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data) as BookingOfferMsg;
        if (msg.type === "booking_offer") setOffer(msg.booking);
        setLog((x) => [`WS: ${ev.data}`, ...x].slice(0, 20));
      } catch {
        setLog((x) => [`WS: ${ev.data}`, ...x].slice(0, 20));
      }
    };
    ws.onopen = () => setLog((x) => ["WS connected", ...x].slice(0, 20));
    ws.onclose = () => setLog((x) => ["WS disconnected", ...x].slice(0, 20));
    return () => ws.close();
  }, [driver]);

  useEffect(() => {
    if (!token) return;
    let stop = false;
    async function tick() {
      try {
        const rows = await apiFetch<Booking[]>("/bookings/my/active", { token });
        if (!stop) setActive(rows[0] ?? null);
        const hist = await apiFetch<{ total_earnings: number }>("/drivers/me/history", { token });
        if (!stop) setEarnings(hist.total_earnings ?? 0);
      } catch (e: any) {
        if (!stop) setLog((x) => [`Error: ${e.message}`, ...x].slice(0, 20));
      }
    }
    tick();
    const id = setInterval(tick, 4000);
    return () => {
      stop = true;
      clearInterval(id);
    };
  }, [token]);

  async function updateStatus(partial: Partial<Driver>) {
    const next = await apiFetch<Driver>("/drivers/me/status", {
      method: "POST",
      token,
      body: JSON.stringify({
        is_online: partial.is_online ?? driver?.is_online ?? false,
        is_available: partial.is_available ?? driver?.is_available ?? true,
        current_lat: partial.current_lat ?? driver?.current_lat,
        current_lng: partial.current_lng ?? driver?.current_lng,
      }),
    });
    setDriver(next);
  }

  async function shareLocation() {
    if (!navigator.geolocation) return setLog((x) => ["Geolocation not available", ...x]);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        updateStatus({ current_lat: pos.coords.latitude, current_lng: pos.coords.longitude }).catch((e) =>
          setLog((x) => [`Error: ${e.message}`, ...x]),
        );
      },
      (err) => setLog((x) => [`Geolocation error: ${err.message}`, ...x]),
      { enableHighAccuracy: true, timeout: 10000 },
    );
  }

  async function respond(accept: boolean) {
    if (!offer) return;
    await apiFetch(`/bookings/${offer.id}/respond`, {
      method: "POST",
      token,
      body: JSON.stringify({ accept }),
    });
    setOffer(null);
  }

  async function startRide() {
    if (!active) return;
    await apiFetch(`/bookings/${active.id}/start`, { method: "POST", token });
  }

  async function endRide() {
    if (!active) return;
    await apiFetch(`/bookings/${active.id}/end`, { method: "POST", token, body: JSON.stringify({}) });
  }

  function logout() {
    clearToken("driver");
    nav("/driver");
  }

  return (
    <div className="card">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h2>Driver Dashboard</h2>
        <button className="secondary" onClick={logout}>
          Logout
        </button>
      </div>

      {driver ? (
        <>
          <p className="muted">
            {driver.name} ({driver.phone})
          </p>
          <p className="muted">Total earnings: ₹{Math.round(earnings)}</p>
          <div className="row">
            <button onClick={() => updateStatus({ is_online: !driver.is_online })}>
              {driver.is_online ? "Go Offline" : "Go Online"}
            </button>
            <button
              className="secondary"
              onClick={() => updateStatus({ is_available: !driver.is_available })}
              disabled={!driver.is_online}
            >
              {driver.is_available ? "Set Busy" : "Set Available"}
            </button>
            <button className="secondary" onClick={shareLocation} disabled={!driver.is_online}>
              Share Location
            </button>
          </div>

          {offer && (
            <div className="card" style={{ marginTop: 16 }}>
              <h3>Incoming Ride Request</h3>
              <p>
                <b>Pickup:</b> {offer.pickup_text}
              </p>
              <p>
                <b>Drop:</b> {offer.drop_text}
              </p>
              <p className="muted">
                Fare est: ₹{Math.round(offer.fare_estimated ?? 0)} | ETA: {Math.round(offer.eta_min ?? 0)} min
              </p>
              <div className="row">
                <button onClick={() => respond(true)}>Accept</button>
                <button className="danger" onClick={() => respond(false)}>
                  Reject
                </button>
                <a
                  className="muted"
                  style={{ alignSelf: "center" }}
                  href={`https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(offer.pickup_text)}`}
                  target="_blank"
                  rel="noreferrer"
                >
                  Navigate
                </a>
              </div>
            </div>
          )}

          {active && (
            <div className="card" style={{ marginTop: 16 }}>
              <h3>Active Ride</h3>
              <p>
                <b>Status:</b> {active.status}
              </p>
              <p>
                <b>Pickup:</b> {active.pickup_text}
              </p>
              <p>
                <b>Drop:</b> {active.drop_text}
              </p>
              <div className="row">
                <button onClick={startRide} disabled={active.status !== "accepted"}>
                  Start Ride
                </button>
                <button className="danger" onClick={endRide} disabled={active.status !== "ongoing"}>
                  End Ride
                </button>
              </div>
            </div>
          )}

          <div style={{ marginTop: 14 }}>
            <h3>Logs</h3>
            <pre className="muted" style={{ whiteSpace: "pre-wrap" }}>
              {log.join("\n")}
            </pre>
          </div>
        </>
      ) : (
        <p className="muted">Loading...</p>
      )}
    </div>
  );
}
