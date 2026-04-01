"use client";

import { useEffect, useState } from "react";
import { apiGet, apiSend } from "@/lib/api";

type Product = { id: number; name: string };
type Pin = {
  id: number;
  title: string;
  description: string;
  hashtags: string;
  seo_score: number | null;
  status: string;
};

export default function GeneratePage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [pid, setPid] = useState<number | "">("");
  const [semi, setSemi] = useState(true);
  const [pin, setPin] = useState<Pin | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    apiGet<Product[]>("/api/products?limit=200")
      .then((p) => {
        setProducts(p);
        if (p.length) setPid((prev) => (prev === "" ? p[0].id : prev));
      })
      .catch((e) => setErr(String(e)));
  }, []);

  async function generate() {
    if (pid === "") return;
    setBusy(true);
    setErr("");
    try {
      const res = await apiSend<Pin>("/api/pins/generate", "POST", {
        product_id: pid,
        semi_auto: semi,
      });
      setPin(res);
    } catch (e) {
      setErr(String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <h1>Generate pin</h1>
      <p>
        Uses OpenAI to produce title, description, hooks, hashtags, board ideas, and
        an SEO score. Semi-auto sends pins to approval; full-auto (toggle off)
        schedules immediately when the scheduler runs.
      </p>
      {err && <p className="error">{err}</p>}
      <div className="card">
        <label htmlFor="prod">Product</label>
        <select
          id="prod"
          value={pid === "" ? "" : String(pid)}
          onChange={(e) => setPid(Number(e.target.value))}
        >
          {products.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name.slice(0, 80)}
            </option>
          ))}
        </select>
        <label style={{ marginTop: "0.75rem" }}>
          <input
            type="checkbox"
            checked={semi}
            onChange={(e) => setSemi(e.target.checked)}
          />{" "}
          Semi-auto (requires approval before scheduling)
        </label>
        <div className="row" style={{ marginTop: "1rem" }}>
          <button type="button" onClick={generate} disabled={busy || pid === ""}>
            {busy ? "Generating…" : "Generate"}
          </button>
        </div>
      </div>
      {pin && (
        <div className="card">
          <h2>Result</h2>
          <p>
            <strong>Status:</strong> <span className="badge">{pin.status}</span>
          </p>
          <p>
            <strong>Title:</strong> {pin.title}
          </p>
          <p>
            <strong>Description:</strong> {pin.description}
          </p>
          <p>
            <strong>Hashtags:</strong> {pin.hashtags}
          </p>
          <p>
            <strong>SEO score:</strong> {pin.seo_score ?? "—"}
          </p>
        </div>
      )}
    </>
  );
}
