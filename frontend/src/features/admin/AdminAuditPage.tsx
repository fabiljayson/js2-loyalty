import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';

import { getAuditLogs } from '../../api/admin';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import { useSession } from '../../auth/session';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

export function AdminAuditPage() {
  const { user } = useSession();
  const [action, setAction] = useState('');
  const [search, setSearch] = useState('');
  const [applied, setApplied] = useState({ action: '', q: '' });

  const logs = useQuery({
    queryKey: ['audit-logs', applied],
    queryFn: () =>
      getAuditLogs({
        action: applied.action || undefined,
        q: applied.q || undefined,
      }),
  });

  if (!user?.is_superuser) {
    return (
      <GlassPanel>
        <p className="text-foreground/70">Admin access required.</p>
      </GlassPanel>
    );
  }

  return (
    <div>
      <PageHeader title="Audit log" description="Recent platform activity." />
      <form
        className="mb-4 flex flex-wrap gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          setApplied({ action, q: search });
        }}
      >
        <input
          className={`${inputClass} max-w-xs`}
          placeholder="Filter by action (e.g. payment)"
          value={action}
          onChange={(e) => setAction(e.target.value)}
        />
        <input
          className={`${inputClass} max-w-xs`}
          placeholder="Search…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button
          type="submit"
          className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white hover:bg-primary-strong"
        >
          Filter
        </button>
      </form>
      <GlassPanel className="overflow-x-auto p-0">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border/30 text-left text-foreground/60">
              <th className="px-4 py-3 font-semibold">Time</th>
              <th className="px-4 py-3 font-semibold">Actor</th>
              <th className="px-4 py-3 font-semibold">Action</th>
              <th className="px-4 py-3 font-semibold">Entity</th>
              <th className="px-4 py-3 font-semibold">Merchant</th>
            </tr>
          </thead>
          <tbody>
            {logs.data?.results.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-6 text-center text-foreground/60">
                  No audit entries.
                </td>
              </tr>
            )}
            {logs.data?.results.map((entry) => (
              <tr key={entry.id} className="border-b border-border/20 last:border-0">
                <td className="whitespace-nowrap px-4 py-3">
                  {new Date(entry.created_at).toLocaleString()}
                </td>
                <td className="px-4 py-3">{entry.actor_email ?? entry.actor_type}</td>
                <td className="px-4 py-3 font-semibold">{entry.action}</td>
                <td className="px-4 py-3 text-foreground/70">
                  {entry.entity_type}
                  {entry.entity_id ? ` · ${entry.entity_id.slice(0, 8)}` : ''}
                </td>
                <td className="px-4 py-3 text-foreground/70">{entry.merchant_slug ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </GlassPanel>
    </div>
  );
}
