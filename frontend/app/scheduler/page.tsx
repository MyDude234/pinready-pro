"use client";

import { useEffect, useState } from "react";
import { apiGet, apiSend } from "@/lib/api";

type Settings = {
  scheduler_enabled: boolean;
  posting_interval_minutes: number;
  daily_post_limit: number;
  posting_mode: string;
  posts_today_count: number;
};

export default function SchedulerPage() {
  const [s, setS] = useState<Settings | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    apiGet<Settings>("/api/settings")
      .then(setS)
      .catch((e) => setErr(String(e)));
  }, []);

  async function toggle(on: boolean) {
    if (!s) return;
    try {
      const u = await apiSend<Settings>("/api/settings", "PATCH", {
        scheduler_enabled: on,
      });
      setS(u);
    } catch (e) {
      setErr(String(e));
    }
  }

  return (
    <>
      <h1>Scheduler</h1>
      <p>
        Celery Beat runs every minute. When enabled, scheduled pins post to your
        active Pinterest account and default board. Full-auto also discovers
        products and generates pins on the configured interval (respecting daily
        limits).
      </p>
      {err && <p className="error">{err}</p>}
      {s && (
        <div className="card">
          <p>
            <strong>Scheduler:</strong> {s.scheduler_enabled ? "On" : "Off"}
          </p>
          <p>
            <strong>Mode:</strong> {s.posting_mode}
          </p>
          <p>
            <strong>Interval:</strong> {s.posting_interval_minutes} min
          </p>
          <p>
            <strong>Daily limit:</strong> {s.daily_post_limit} — posted today:{" "}
            {s.posts_today_count}
          </p>
          <div className="row" style={{ marginTop: "1rem" }}>
            <button type="button" onClick={() => toggle(true)}>
              Enable scheduler
            </button>
            <button
              type="button"
              className="secondary"
              onClick={() => toggle(false)}
            >
              Disable scheduler
            </button>
          </div>
          <p style={{ marginTop: "1rem" }} className="muted">
            Edit niche, limits, and mode on the Niche settings page.
          </p>
        </div>
      )}
    </>
  );
}
