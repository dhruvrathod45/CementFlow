// The current user's profile. Entirely read-only - there is no endpoint to
// change a name or password, so this screen displays and does not edit.
//
// Reads the auth store rather than calling /auth/me again: the user was already
// loaded at startup.
import { PageHeader } from "../components/Layout";
import { useAuth } from "../stores/auth";

export default function Settings() {
  const user = useAuth((s) => s.user);
  return (
    <div>
      <PageHeader title="Profile & Settings" />
      <div className="max-w-lg space-y-4 p-6">
        <div className="card p-5">
          <h3 className="mb-3 text-sm font-semibold">Account</h3>
          <dl className="space-y-2 text-sm">
            <Row label="Name" value={user?.name} />
            <Row label="Email" value={user?.email} />
            <Row label="Role" value={user?.role} />
            <Row label="Member since" value={user?.created_at ? new Date(user.created_at).toLocaleDateString() : "—"} />
          </dl>
        </div>
        <div className="card p-5 text-sm text-ink-500">
          <h3 className="mb-2 text-sm font-semibold text-ink-900">About CementFlow</h3>
          <p>
            CementFlow is an academic cement logistics and dispatch planning project developed by
            Dhruv Rathod. It uses FastAPI, PostgreSQL/PostGIS and a React dashboard. The routing
            engine may use Google OR-Tools on supported platforms or a clearly identified baseline
            fallback. Vehicle movement is a simulation unless connected to a real GPS source.
          </p>
          <p className="mt-3">
            Developed by <strong>Dhruv Rathod</strong>, Third-Year B.Tech CSE (AI &amp; ML).
          </p>
        </div>
      </div>
    </div>
  );
}

// A label/value row. Kept local rather than in components/ui.tsx because only
// this screen uses it - see components/README.md on that rule.
function Row({ label, value }: { label: string; value?: string | null }) {
  return (
    <div className="flex justify-between border-b border-ink-100 py-1.5 last:border-0">
      <dt className="text-ink-400">{label}</dt>
      <dd className="font-medium">{value}</dd>
    </div>
  );
}
