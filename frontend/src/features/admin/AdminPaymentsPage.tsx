import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { confirmPayment, getAdminPayments } from '../../api/admin';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import { useSession } from '../../auth/session';
import type { AdminPayment } from '../../types/api';

function statusBadge(status: string) {
  const styles: Record<string, string> = {
    succeeded: 'bg-success/15 text-success',
    pending: 'bg-warning/15 text-warning',
    failed: 'bg-danger/15 text-danger',
    refunded: 'bg-foreground/10 text-foreground/60',
  };
  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${styles[status] ?? 'bg-foreground/10 text-foreground/60'}`}
    >
      {status}
    </span>
  );
}

export function AdminPaymentsPage() {
  const { user } = useSession();
  const queryClient = useQueryClient();
  const [filter, setFilter] = useState<'all' | 'pending'>('pending');
  const payments = useQuery({ queryKey: ['admin-payments'], queryFn: getAdminPayments });

  const confirm = useMutation({
    mutationFn: (id: string) => confirmPayment(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['admin-payments'] }),
  });

  if (!user?.is_superuser) {
    return (
      <GlassPanel>
        <p className="text-foreground/70">Admin access required.</p>
      </GlassPanel>
    );
  }

  const rows = (payments.data?.results ?? []).filter(
    (p: AdminPayment) => filter === 'all' || p.status === 'pending',
  );

  return (
    <div>
      <PageHeader title="Payments" description="Manual payment confirmations." />
      <div className="mb-4 flex gap-2">
        {(['pending', 'all'] as const).map((f) => (
          <button
            key={f}
            type="button"
            onClick={() => setFilter(f)}
            className={`rounded-md px-3 py-1.5 text-sm font-bold transition-colors ${
              filter === f ? 'bg-primary text-white' : 'bg-primary-soft/60 text-foreground/80'
            }`}
          >
            {f === 'pending' ? 'Pending' : 'All'}
          </button>
        ))}
      </div>
      <div className="flex flex-col gap-3">
        {payments.isPending && <p className="text-foreground/70">Loading…</p>}
        {rows.length === 0 && (
          <GlassPanel>
            <p className="text-foreground/70">No payments.</p>
          </GlassPanel>
        )}
        {rows.map((payment) => (
          <GlassPanel key={payment.id} className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base font-bold">
                  {payment.amount} {payment.currency}
                </h3>
                {statusBadge(payment.status)}
              </div>
              <p className="mt-1 text-sm text-foreground/70">
                {payment.merchant_slug} · {payment.plan_name ?? 'plan'} ·{' '}
                {payment.provider} · {new Date(payment.created_at).toLocaleString()}
              </p>
              {payment.payer_phone && (
                <p className="text-xs font-semibold text-foreground/50">
                  Payer: {payment.payer_phone}
                </p>
              )}
            </div>
            {payment.status === 'pending' && (
              <button
                type="button"
                onClick={() => confirm.mutate(payment.id)}
                disabled={confirm.isPending}
                className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
              >
                Confirm payment
              </button>
            )}
          </GlassPanel>
        ))}
      </div>
      {confirm.isError && (
        <p role="alert" className="mt-3 text-sm font-semibold text-danger">
          {confirm.error instanceof Error ? confirm.error.message : 'Confirmation failed.'}
        </p>
      )}
    </div>
  );
}
