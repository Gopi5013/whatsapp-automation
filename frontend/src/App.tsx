import { Link, Route, Routes } from "react-router-dom";
import DriverDashboard from "./pages/DriverDashboard";
import DriverLogin from "./pages/DriverLogin";
import AdminDashboard from "./pages/AdminDashboard";
import AdminLogin from "./pages/AdminLogin";

export default function App() {
  return (
    <div className="container">
      <header className="topbar">
        <div className="brand">Taxi WhatsApp Automation</div>
        <nav className="nav">
          <Link to="/driver">Driver</Link>
          <Link to="/admin">Admin</Link>
        </nav>
      </header>

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/driver" element={<DriverLogin />} />
        <Route path="/driver/dashboard" element={<DriverDashboard />} />
        <Route path="/admin" element={<AdminLogin />} />
        <Route path="/admin/dashboard" element={<AdminDashboard />} />
      </Routes>
    </div>
  );
}

function Home() {
  return (
    <div className="card">
      <h2>Welcome</h2>
      <p>Use the Driver or Admin portals to test real-time dispatch.</p>
      <ul>
        <li>
          Driver: <code>/driver</code>
        </li>
        <li>
          Admin: <code>/admin</code>
        </li>
      </ul>
    </div>
  );
}

