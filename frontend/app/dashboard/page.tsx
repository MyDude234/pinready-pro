"use client";

import { useEffect, useState } from "react";
import { apiGet } from "@/lib/api";

type Settings = {
  niche_keyword: string;
  posting_mode: string;
  scheduler_enabled: boolean;
  posts_today_count: number;
  daily_post_limit: number;
};

export default function DashboardPage() {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    apiGet<Settings>("/api/settings")
      .then(setSettings)
      .catch((e) => setErr(e instanceof Error ? e.message : "Failed to load"));
  }, []);

  return (
    <>
      <h1>Dashboard</h1>
      <p>
        PinReady Pro helps you discover products in your niche, generate pins with
        OpenAI, and schedule posts to Pinterest. Run the stack with Docker and
        connect your Pinterest app credentials.
      </p>
      {err && <p className="error">{err}</p>}
      {settings && (
        <div className="card">
          <div className="row">
            <span className="badge">Niche</span>
            <span>{settings.niche_keyword || "Not set"}</span>
          </div>
          <div className="row" style={{ marginTop: "0.75rem" }}>
            <span className="badge">Mode</span>
            <span>{settings.posting_mode}</span>
          </div>
          <div className="row" style={{ marginTop: "0.75rem" }}>
            <span className="badge">Scheduler</span>
            <span>{settings.scheduler_enabled ? "On" : "Off"}</span>
          </div>
          <div className="row" style={{ marginTop: "0.75rem" }}>
            <span className="badge">Posts today</span>
            <span>
              {settings.posts_today_count} / {settings.daily_post_limit}
            </span>
          </div>
        </div>
      )}
    </>
  );
}
