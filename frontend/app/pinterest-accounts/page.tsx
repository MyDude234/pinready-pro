"use client";

import { useEffect, useState, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { apiGet, apiSend } from "@/lib/api";

type Account = {
  id: number;
  display_name: string;
  is_active: boolean;
  default_board_id: string | null;
};
type Board = { id: string; name: string };

function PinterestInner() {
  const params = useSearchParams();
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [boards, setBoards] = useState<Board[]>([]);
  const [err, setErr] = useState("");
  const apiBase =
    typeof window !== "undefined"
      ? process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
      : "";

  useEffect(() => {
    const e = params.get("error");
    if (e) setErr(decodeURIComponent(e));
    const c = params.get("connected");
    if (c) {
      /* refresh list after OAuth */
    }
  }, [params]);

  async function load() {
    setErr("");
    try {
      const a = await apiGet<Account[]>("/api/pinterest/accounts");
      setAccounts(a);
    } catch (e) {
      setErr(String(e));
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function loadBoards() {
    try {
      const b = await apiGet<Board[]>("/api/pinterest/boards");
      setBoards(b);
    } catch (e) {
      setErr(String(e));
    }
  }

  async function activate(id: number) {
    await apiSend(`/api/pinterest/accounts/${id}/activate`, "POST", {});
    await load();
  }

  async function saveBoard(id: number, boardId: string) {
    await apiSend(`/api/pinterest/accounts/${id}`, "PATCH", {
      default_board_id: boardId,
    });
    await load();
  }

  return (
    <>
      <h1>Pinterest accounts</h1>
      <p>
        Connect one or more Pinterest accounts via OAuth. Set an active account
        and choose a default board for posting.
      </p>
      {err && <p className="error">{err}</p>}
      <div className="row" style={{ marginBottom: "1rem" }}>
        <a className="btn" href={`${apiBase}/auth/pinterest/login`}>
          Connect Pinterest
        </a>
        <button type="button" className="secondary" onClick={loadBoards}>
          Load boards
        </button>
      </div>
      <div className="card">
        {accounts.map((a) => (
          <div key={a.id} style={{ marginBottom: "1rem" }}>
            <p>
              <strong>{a.display_name}</strong>{" "}
              {a.is_active ? (
                <span className="badge">Active</span>
              ) : (
                <button type="button" onClick={() => activate(a.id)}>
                  Set active
                </button>
              )}
            </p>
            <label>Default board ID</label>
            <div className="row">
              <input
                defaultValue={a.default_board_id || ""}
                placeholder="Board ID from Pinterest"
                id={`board-${a.id}`}
              />
              <button
                type="button"
                onClick={() => {
                  const el = document.getElementById(
                    `board-${a.id}`
                  ) as HTMLInputElement;
                  saveBoard(a.id, el?.value || "");
                }}
              >
                Save board
              </button>
            </div>
          </div>
        ))}
        {accounts.length === 0 && (
          <p className="muted">No accounts connected yet.</p>
        )}
      </div>
      {boards.length > 0 && (
        <div className="card">
          <h2>Boards (from Pinterest)</h2>
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>ID</th>
              </tr>
            </thead>
            <tbody>
              {boards.map((b) => (
                <tr key={b.id}>
                  <td>{b.name}</td>
                  <td>
                    <code style={{ fontSize: "0.8rem" }}>{b.id}</code>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}

export default function PinterestAccountsPage() {
  return (
    <Suspense fallback={<p>Loading…</p>}>
      <PinterestInner />
    </Suspense>
  );
}
