import { useQuery } from '@tanstack/react-query';

import { getMerchantDashboard } from '../../api/analytics';
import { PageHeader, StatCard } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';

export function MerchantDashboardPage() {
  const dashboard = useQuery({
    queryKey: ['merchant-dashboard'],
    queryFn: getMerchantDashboard,
  });

  if (dashboard.isPending) {
    return <p className="text-foreground/70">Loading dashboard…</p>;
  }
  if (dashboard.isError) {
    return (
      <GlassPanel>
        <p className="text-danger">Unable to load dashboard stats.</p>
      </GlassPanel>
    );
  }

  const stats = dashboard.data.stats;

  return (
    <div>
      <PageHeader title="Dashboard" description="Loyalty activity overview." />
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
        <StatCard label="Active programs" value={stats.active_programs} />
        <StatCard label="Total cards" value={stats.total_cards} />
        <StatCard label="Active cards" value={stats.active_cards} />
        <StatCard label="Completed cards" value={stats.completed_cards} />
        <StatCard label="Unique customers" value={stats.unique_customers} />
        <StatCard label="Stamps today" value={stats.stamps_today} />
        <StatCard label="Stamps (7 days)" value={stats.stamps_7d} />
        <StatCard label="Stamps (30 days)" value={stats.stamps_30d} />
        <StatCard label="Stamps earned (30d)" value={stats.stamps_30d_total} />
        <StatCard label="Rewards unlocked" value={stats.rewards_unlocked} />
        <StatCard label="Rewards redeemed" value={stats.rewards_redeemed} />
        <StatCard label="Redemptions (30d)" value={stats.redemptions_30d} />
      </div>
    </div>
  );
}
