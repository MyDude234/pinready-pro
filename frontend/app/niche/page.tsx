"use client";

import { useEffect, useState } from "react";
import { apiGet, apiSend } from "@/lib/api";

type Settings = {
  niche_keyword: string;
  posting_mode: string;
  posting_interval_minutes: number;
  daily_post_limit: number;
  scheduler_enabled: boolean;
};

export default function NichePage() {
  const [s, setS] = useState<Settings | null>(null);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    apiGet<Settings>("/api/settings")
      .then(setS)
      .catch((e) => setErr(String(e)));
  }, []);

  async function save() {
    if (!s) return;
    setMsg("");
    setErr("");
    try {
      const updated = await apiSend<Settings>("/api/settings", "PATCH", {
        niche_keyword: s.niche_keyword,
        posting_mode: s.posting_mode,
        posting_interval_minutes: s.posting_interval_minutes,
        daily_post_limit: s.daily_post_limit,
        scheduler_enabled: s.scheduler_enabled,
      });
      setS(updated);
      setMsg("Saved.");
    } catch (e) {
      setErr(String(e));
    }
  }

  if (!s && !err) return <p className="muted">Loading…</p>;

  return (
    <>
      <h1>Niche settings</h1>
      <p>Define your niche keyword for discovery and AI context.</p>
      {err && <p className="error">{err}</p>}
      {s && (
        <div className="card">
          <label htmlFor="niche">Niche keyword</label>
          <input
            id="niche"
            value={s.niche_keyword}
            onChange={(e) => setS({ ...s, niche_keyword: e.target.value })}
          />
          <h2>Automation mode</h2>
          <select
            value={s.posting_mode}
            onChange={(e) => setS({ ...s, posting_mode: e.target.value })}
          >
            <option value="semi_auto">Semi-auto (approval)</option>
            <option value="full_auto">Full-auto</option>
          </select>
          <h2>Scheduler</h2>
          <label>
            <input
              type="checkbox"
              checked={s.scheduler_enabled}
              onChange={(e) =>
                setS({ ...s, scheduler_enabled: e.target.checked })
              }
            />{" "}
            Enable scheduler (Celery + Redis)
          </label>
          <h2>Limits</h2>
          <label htmlFor="interval">Posting interval (minutes)</label>
          <input
            id="interval"
            type="number"
            min={1}
            value={s.posting_interval_minutes}
            onChange={(e) =>
              setS({
                ...s,
                posting_interval_minutes: Number(e.target.value) || 60,
              })
            }
          />
          <label htmlFor="daily">Daily post limit</label>
          <input
            id="daily"
            type="number"
            min={1}
            value={s.daily_post_limit}
            onChange={(e) =>
              setS({ ...s, daily_post_limit: Number(e.target.value) || 10 })
            }
          />
          <div className="row" style={{ marginTop: "1rem" }}>
            <button type="button" onClick={save}>
              Save settings
            </button>
            {msg && <span className="success">{msg}</span>}
          </div>
        </div>
      )}
    </>
  );
}
