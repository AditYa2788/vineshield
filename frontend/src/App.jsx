import { useEffect, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL;

export default function App() {
  const [status, setStatus] = useState("loading");
  const [data, setData] = useState(null);

  useEffect(() => {
    if (!API_URL) {
      setStatus("no-url");
      return;
    }
    fetch(`${API_URL}/hello`)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((json) => {
        setData(json);
        setStatus("ok");
      })
      .catch(() => setStatus("error"));
  }, []);

  return (
    <main className="page">
      <h1>द्राक्ष कवच</h1>
      <p className="sub">Draksha Kavach · थंडीपासून द्राक्षबागेचे संरक्षण</p>

      <section className="card">
        <h2>API status</h2>
        {status === "loading" && <p>Checking…</p>}
        {status === "no-url" && <p>VITE_API_URL is not set.</p>}
        {status === "error" && <p className="bad">Could not reach the API.</p>}
        {status === "ok" && (
          <>
            <p className="good">{data.message}</p>
            <p className="meta">
              AWS Lambda · {data.region} · {data.time}
            </p>
          </>
        )}
      </section>
    </main>
  );
}
