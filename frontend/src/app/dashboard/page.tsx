"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api/client";
import { useAuth } from "@/features/authentication/useAuth";

type Health = { status: string; database: string; version: string };
type Job = import("@/lib/api/schema").components["schemas"]["JobOut"];

const STATUS_COLORS: Record<string, string> = {
  succeeded: "ok",
  failed: "bad",
  running: "pending",
  queued: "pending",
  cancelled: "muted",
};

export default function DashboardPage() {
  const { user, loading, logout } = useAuth();
  const router = useRouter();

  const [health, setHealth] = useState<Health | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [jobTotal, setJobTotal] = useState(0);
  const [loadError, setLoadError] = useState<string | null>(null);

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [loading, user, router]);

  useEffect(() => {
    if (!user) return;
    let cancelled = false;
    (async () => {
      const [h, j] = await Promise.all([api.GET("/api/health"), api.GET("/api/jobs")]);
      if (cancelled) return;
      if (h.data) setHealth(h.data as Health);
      if (j.data) {
        setJobs(j.data.items);
        setJobTotal(j.data.total);
      } else {
        setLoadError("Could not load data from the API.");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [user]);

  if (loading || !user) {
    return (
      <main className="page-center">
        <div className="spinner" aria-label="Loading" />
      </main>
    );
  }

  const displayName = user.email.split("@")[0];

  return (
    <main className="dash">
      <header className="dash-header">
        <div className="brand">
          <span className="brand-mark">▶</span> Media Manager
        </div>
        <div className="user-chip">
          <span className="avatar" aria-hidden>
            {displayName.charAt(0).toUpperCase()}
          </span>
          <span className="user-email">{user.email}</span>
          <button className="btn-ghost" onClick={logout}>
            Sign out
          </button>
        </div>
      </header>

      <section className="hero">
        <h1>Welcome, {displayName} 👋</h1>
        <p className="muted">
          The foundation is live: accounts, health checks, and job tracking are connected to the
          FastAPI backend.
        </p>
      </section>

      {loadError && <p className="form-error" role="alert">{loadError}</p>}

      <div className="grid">
        <section className="card">
          <h2>System health</h2>
          {health ? (
            <dl className="kv">
              <div>
                <dt>Status</dt>
                <dd>
                  <span className={`badge ${health.status === "ok" ? "ok" : "bad"}`}>
                    {health.status}
                  </span>
                </dd>
              </div>
              <div>
                <dt>Database</dt>
                <dd>
                  <span className={`badge ${health.database === "ok" ? "ok" : "bad"}`}>
                    {health.database}
                  </span>
                </dd>
              </div>
              <div>
                <dt>API version</dt>
                <dd>{health.version}</dd>
              </div>
            </dl>
          ) : (
            <div className="spinner" aria-label="Loading health" />
          )}
        </section>

        <section className="card">
          <h2>
            Jobs <span className="badge muted">{jobTotal}</span>
          </h2>
          {jobs.length > 0 ? (
            <table className="jobs-table">
              <thead>
                <tr>
                  <th>Type</th>
                  <th>Status</th>
                  <th>Progress</th>
                  <th>Created</th>
                </tr>
              </thead>
              <tbody>
                {jobs.map((job) => (
                  <tr key={job.id}>
                    <td>{job.type}</td>
                    <td>
                      <span className={`badge ${STATUS_COLORS[job.status] ?? "muted"}`}>
                        {job.status}
                      </span>
                    </td>
                    <td>{Math.round(job.progress)}%</td>
                    <td className="muted">{new Date(job.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <div className="empty-state">
              <p className="muted">
                No jobs yet. Analysis and render jobs will appear here from milestone 2 onward.
              </p>
            </div>
          )}
        </section>
      </div>

      <footer className="dash-footer muted">
        Milestone 1 · foundation — API docs at <code>/docs</code> on the backend (port 8000)
      </footer>
    </main>
  );
}
