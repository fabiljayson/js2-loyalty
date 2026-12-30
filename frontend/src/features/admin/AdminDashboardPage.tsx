import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { getAdminMerchants, getPlatformStats, setMerchantStatus } from '../../api/admin';
import { PageHeader, StatCard } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import { useSession } from '../../auth/session';

export function AdminDashboardPage() {
  const { user } = useSession();
  if (!user?.is_superuser) {
    return (
      <GlassPanel>
        <p className="text-foreground/70">Admin access required.</p>
      </GlassPanel>
    );
  }
  return <AdminHome />;
}

function AdminHome() {
  const queryClient = useQueryClient();
  const merchants = useQuery({ queryKey: ['admin-merchants'], queryFn: getAdminMerchants });
  const statsQuery = useQuery({
    queryKey: ['admin-analytics'],
    queryFn: getPlatformStats,
  });

  const setStatus = useMutation({
    mutationFn: ({ id, status }: { id: string; status: 'active' | 'suspended' }) =>
      setMerchantStatus(id, status),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['admin-merchants'] }),
  });

  const stats = statsQuery.data?.stats;

  return (
    <div>
      <PageHeader title="Admin" description="Platform overview and merchant approvals." />
      {stats && (
        <div className="mb-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
          <StatCard label="Merchants" value={stats.merchants_total} />
          <StatCard label="Active" value={stats.merchants_active} />
          <StatCard label="Pending" value={stats.merchants_pending} />
          <StatCard label="Users" value={stats.users_total} />
          <StatCard label="Customers" value={stats.customers_total} />
          <StatCard label="Loyalty cards" value={stats.loyalty_cards_total} />
          <StatCard label="Stamp transactions" value={stats.stamp_transactions_total} />
          <StatCard label="Payments total" value={stats.payments_succeeded_total} />
        </div>
      )}

      <h2 className="mb-3 text-lg font-bold">Merchants</h2>
      <div className="flex flex-col gap-3">
        {merchants.data?.results.map((merchant) => (
          <GlassPanel key={merchant.id} className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold">{merchant.display_name}</h3>
                <span
                  className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${
                    merchant.status === 'active'
                      ? 'bg-success/15 text-success'
                      : merchant.status === 'pending'
                        ? 'bg-warning/15 text-warning'
                        : 'bg-danger/15 text-danger'
                  }`}
                >
                  {merchant.status}
                </span>
              </div>
              <p className="mt-1 text-sm text-foreground/70">
                {merchant.slug} · {merchant.owner_email ?? merchant.email} · {merchant.country}
              </p>
            </div>
            <div className="flex gap-2">
              {merchant.status !== 'active' && (
                <button
                  type="button"
                  onClick={() => setStatus.mutate({ id: merchant.id, status: 'active' })}
                  className="rounded-md bg-primary px-3 py-1.5 text-xs font-bold text-white hover:bg-primary-strong"
                >
                  Approve
                </button>
              )}
              {merchant.status === 'active' && (
                <button
                  type="button"
                  onClick={() => setStatus.mutate({ id: merchant.id, status: 'suspended' })}
                  className="rounded-md border border-danger/40 px-3 py-1.5 text-xs font-bold text-danger hover:bg-danger/10"
                >
                  Suspend
                </button>
              )}
            </div>
          </GlassPanel>
        ))}
      </div>
    </div>
  );
}
