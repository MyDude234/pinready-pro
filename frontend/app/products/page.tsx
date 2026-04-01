"use client";

import { useEffect, useState } from "react";
import { apiGet, apiSend } from "@/lib/api";

type Product = {
  id: number;
  name: string;
  price: string | null;
  rating: number | null;
  affiliate_url: string;
  image_url: string | null;
  niche_keyword: string;
};

export default function ProductsPage() {
  const [items, setItems] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");
  const [discLoading, setDiscLoading] = useState(false);

  async function load() {
    setErr("");
    try {
      const data = await apiGet<Product[]>("/api/products");
      setItems(data);
    } catch (e) {
      setErr(String(e));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function discover() {
    setDiscLoading(true);
    setErr("");
    try {
      await apiSend<Product[]>("/api/discover/amazon?limit=12", "POST");
      await load();
    } catch (e) {
      setErr(String(e));
    } finally {
      setDiscLoading(false);
    }
  }

  if (loading) return <p className="muted">Loading…</p>;

  return (
    <>
      <h1>Products</h1>
      <p>Discover Amazon products for your current niche and review saved items.</p>
      <div className="row" style={{ marginBottom: "1rem" }}>
        <button type="button" onClick={discover} disabled={discLoading}>
          {discLoading ? "Discovering…" : "Discover from Amazon"}
        </button>
      </div>
      {err && <p className="error">{err}</p>}
      <div className="card" style={{ overflowX: "auto" }}>
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Price</th>
              <th>Rating</th>
              <th>Link</th>
            </tr>
          </thead>
          <tbody>
            {items.map((p) => (
              <tr key={p.id}>
                <td>{p.name}</td>
                <td>{p.price ?? "—"}</td>
                <td>{p.rating ?? "—"}</td>
                <td>
                  <a href={p.affiliate_url} target="_blank" rel="noreferrer">
                    Open
                  </a>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {items.length === 0 && <p className="muted">No products yet.</p>}
      </div>
    </>
  );
}
