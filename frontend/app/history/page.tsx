"use client";

import { useEffect, useState } from "react";
import { apiGet, apiSend } from "@/lib/api";

type Pin = {
  id: number;
  title: string;
  status: string;
  scheduled_at: string | null;
  posted_at: string | null;
  pinterest_pin_id: string | null;
  error_message: string | null;
};

export default function HistoryPage() {
  const [pins, setPins] = useState<Pin[]>([]);
  const [filter, setFilter] = useState<string>("");
  const [err, setErr] = useState("");

  async function load() {
    setErr("");
    try {
      const q = filter ? `?status=${encodeURIComponent(filter)}` : "";
      const data = await apiGet<Pin[]>(`/api/pins${q}`);
      setPins(data);
    } catch (e) {
      setErr(String(e));
    }
  }

  useEffect(() => {
    load();
  }, [filter]);

  async function approve(id: number) {
    await apiSend(`/api/pins/${id}/approve`, "POST", {});
    await load();
  }

  async function schedule(id: number) {
    await apiSend(`/api/pins/${id}/schedule`, "POST", {});
    await load();
  }

  return (
    <>
      <h1>History</h1>
      <p>Review pin statuses, approve semi-auto pins, and send approved pins to the queue.</p>
      {err && <p className="error">{err}</p>}
      <div className="row" style={{ marginBottom: "1rem" }}>
        <label>
          Filter status{" "}
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            style={{ width: "auto", maxWidth: "200px" }}
          >
            <option value="">All</option>
            <option value="pending_approval">Pending approval</option>
            <option value="approved">Approved</option>
            <option value="scheduled">Scheduled</option>
            <option value="posted">Posted</option>
            <option value="failed">Failed</option>
          </select>
        </label>
        <button type="button" className="secondary" onClick={load}>
          Refresh
        </button>
      </div>
      <div className="card" style={{ overflowX: "auto" }}>
        <table>
          <thead>
            <tr>
              <th>Title</th>
              <th>Status</th>
              <th>Scheduled</th>
              <th>Posted</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {pins.map((p) => (
              <tr key={p.id}>
                <td>{p.title.slice(0, 60)}</td>
                <td>
                  <span className="badge">{p.status}</span>
                </td>
                <td>{p.scheduled_at || "—"}</td>
                <td>{p.posted_at || "—"}</td>
                <td>
                  {p.status === "pending_approval" && (
                    <button type="button" onClick={() => approve(p.id)}>
                      Approve
                    </button>
                  )}
                  {(p.status === "pending_approval" ||
                    p.status === "approved") && (
                    <button
                      type="button"
                      className="secondary"
                      style={{ marginLeft: "0.35rem" }}
                      onClick={() => schedule(p.id)}
                    >
                      Schedule now
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {pins.length === 0 && <p className="muted">No pins yet.</p>}
        {pins.some((p) => p.error_message) && (
          <p className="error" style={{ marginTop: "1rem" }}>
            Some pins failed — check the API for error_message on each row.
          </p>
        )}
      </div>
    </>
  );
}
