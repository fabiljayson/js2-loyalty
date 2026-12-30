import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { getMyInvoices, getMySubscription, getPlans, subscribeToPlan } from '../../api/billing';
import { PageHeader, StatCard } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import type { SubscriptionPlan } from '../../types/api';

function statusBadge(status: string) {
  const styles: Record<string, string> = {
    active: 'bg-success/15 text-success',
    pending: 'bg-warning/15 text-warning',
    grace_period: 'bg-warning/15 text-warning',
    past_due: 'bg-warning/15 text-warning',
    expired: 'bg-danger/15 text-danger',
    cancelled: 'bg-foreground/10 text-foreground/60',
    suspended: 'bg-danger/15 text-danger',
  };
  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${styles[status] ?? 'bg-foreground/10 text-foreground/60'}`}
    >
      {status.replace('_', ' ')}
    </span>
  );
}

function PlanCard({
  plan,
  currentPlanId,
  onSubscribe,
  pending,
}: {
  plan: SubscriptionPlan;
  currentPlanId?: string;
  onSubscribe: (planId: string) => void;
  pending: boolean;
}) {
  const isCurrent = plan.id === currentPlanId;
  return (
    <GlassPanel className="flex flex-col">
      <h3 className="text-lg font-bold">{plan.name}</h3>
      <p className="mt-1 text-3xl font-bold text-primary-strong">
        {plan.price} {plan.currency}
        <span className="text-sm font-semibold text-foreground/60">/{plan.billing_interval}</span>
      </p>
      {plan.description && (
        <p className="mt-2 text-sm text-foreground/70">{plan.description}</p>
      )}
      <ul className="mt-3 flex flex-col gap-1 text-sm text-foreground/80">
        {Object.entries(plan.limits).map(([key, value]) => (
          <li key={key} className="font-semibold">
            {key.replace(/_/g, ' ')}: {value ?? 'unlimited'}
          </li>
        ))}
      </ul>
      <button
        type="button"
        disabled={pending || isCurrent}
        onClick={() => onSubscribe(plan.id)}
        className="mt-4 rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
      >
        {isCurrent ? 'Current plan' : 'Subscribe'}
      </button>
    </GlassPanel>
  );
}

export function BillingPage() {
  const queryClient = useQueryClient();
  const plans = useQuery({ queryKey: ['plans'], queryFn: getPlans });
  const subscription = useQuery({
    queryKey: ['my-subscription'],
    queryFn: getMySubscription,
  });
  const invoices = useQuery({ queryKey: ['my-invoices'], queryFn: getMyInvoices });

  const subscribe = useMutation({
    mutationFn: (planId: string) => subscribeToPlan(planId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['my-subscription'] });
      queryClient.invalidateQueries({ queryKey: ['my-invoices'] });
    },
  });

  const current = subscription.data?.subscription ?? null;

  return (
    <div>
      <PageHeader title="Billing" description="Subscription plan and invoices." />

      {current && (
        <GlassPanel className="mb-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold">Current subscription</h2>
              <p className="text-sm text-foreground/70">
                {current.plan.name} · renews{' '}
                {current.current_period_end
                  ? new Date(current.current_period_end).toLocaleDateString()
                  : '—'}
              </p>
            </div>
            {statusBadge(current.status)}
          </div>
          <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
            <StatCard label="Status" value={current.status.replace('_', ' ')} />
            <StatCard label="Plan" value={current.plan.name} />
            <StatCard label="Price" value={`${current.plan.price} ${current.plan.currency}`} />
            <StatCard
              label="Grace ends"
              value={
                current.grace_period_end
                  ? new Date(current.grace_period_end).toLocaleDateString()
                  : '—'
              }
            />
          </div>
        </GlassPanel>
      )}

      <h2 className="mb-3 text-lg font-bold">Plans</h2>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {plans.data?.results.map((plan) => (
          <PlanCard
            key={plan.id}
            plan={plan}
            currentPlanId={current?.plan.id}
            pending={subscribe.isPending}
            onSubscribe={(id) => subscribe.mutate(id)}
          />
        ))}
      </div>
      {subscribe.isError && (
        <p role="alert" className="mt-3 text-sm font-semibold text-danger">
          {subscribe.error instanceof Error ? subscribe.error.message : 'Subscription failed.'}
        </p>
      )}
      {subscribe.isSuccess && (
        <p className="mt-3 text-sm font-semibold text-success">
          Payment initiated — an admin will confirm it shortly.
        </p>
      )}

      <h2 className="mb-3 mt-8 text-lg font-bold">Invoices</h2>
      <GlassPanel className="overflow-x-auto p-0">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border/30 text-left text-foreground/60">
              <th className="px-4 py-3 font-semibold">Invoice</th>
              <th className="px-4 py-3 font-semibold">Period</th>
              <th className="px-4 py-3 font-semibold">Total</th>
              <th className="px-4 py-3 font-semibold">Status</th>
              <th className="px-4 py-3 font-semibold">Issued</th>
            </tr>
          </thead>
          <tbody>
            {invoices.data?.results.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-6 text-center text-foreground/60">
                  No invoices yet.
                </td>
              </tr>
            )}
            {invoices.data?.results.map((invoice) => (
              <tr key={invoice.id} className="border-b border-border/20 last:border-0">
                <td className="px-4 py-3 font-semibold">{invoice.invoice_number}</td>
                <td className="px-4 py-3">
                  {invoice.period_start && invoice.period_end
                    ? `${new Date(invoice.period_start).toLocaleDateString()} – ${new Date(invoice.period_end).toLocaleDateString()}`
                    : '—'}
                </td>
                <td className="px-4 py-3 font-semibold">
                  {invoice.total} {invoice.currency}
                </td>
                <td className="px-4 py-3">{statusBadge(invoice.status)}</td>
                <td className="px-4 py-3">{new Date(invoice.issued_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </GlassPanel>
    </div>
  );
}
