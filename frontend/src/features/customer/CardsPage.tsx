import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import QRCode from 'qrcode';
import { useEffect, useState } from 'react';

import { enrollInProgram, getCustomerPrograms, getMyCards, issueCardToken } from '../../api/loyalty';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import type { LoyaltyCard, QRTokenResponse } from '../../types/api';

function ProgressBar({ count, target }: { count: number; target: number | null }) {
  const pct = target ? Math.min(100, Math.round((count / target) * 100)) : 0;
  return (
    <div
      className="h-2.5 w-full overflow-hidden rounded-full bg-primary-soft/50"
      role="progressbar"
      aria-valuenow={count}
      aria-valuemin={0}
      aria-valuemax={target ?? undefined}
      aria-label={`${count} of ${target ?? '?'} stamps`}
    >
      <div
        className="h-full rounded-full bg-primary transition-[width] duration-200"
        style={{ width: `${pct}%` }}
      />
    </div>
  );
}

function CardQr({ card }: { card: LoyaltyCard }) {
  const [qr, setQr] = useState<QRTokenResponse | null>(null);
  const [qrDataUrl, setQrDataUrl] = useState('');
  const [secondsLeft, setSecondsLeft] = useState(0);

  const issue = useMutation({
    mutationFn: () => issueCardToken(card.id),
    onSuccess: (data) => {
      setQr(data);
      setSecondsLeft(Math.max(0, Math.floor((new Date(data.expires_at).getTime() - Date.now()) / 1000)));
    },
  });

  useEffect(() => {
    if (!qr?.token) return;
    QRCode.toDataURL(qr.token, { margin: 1, width: 220 }).then(setQrDataUrl);
  }, [qr?.token]);

  useEffect(() => {
    if (!qr) return;
    const timer = setInterval(() => {
      setSecondsLeft((s) => {
        if (s <= 1) {
          setQr(null);
          setQrDataUrl('');
          return 0;
        }
        return s - 1;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [qr]);

  if (!qr) {
    return (
      <button
        type="button"
        onClick={() => issue.mutate()}
        disabled={issue.isPending}
        className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
      >
        {issue.isPending ? 'Generating…' : 'Show QR'}
      </button>
    );
  }

  return (
    <div className="flex flex-col items-center gap-2">
      {qrDataUrl ? (
        <img src={qrDataUrl} alt={`QR code for ${card.program_name}`} className="rounded-md bg-white p-2" />
      ) : (
        <div className="h-[220px] w-[220px] animate-pulse rounded-md bg-primary-soft/40" />
      )}
      <p className="text-xs font-semibold text-foreground/60">
        Refreshes in {secondsLeft}s — single use
      </p>
    </div>
  );
}

function LoyaltyCardItem({ card }: { card: LoyaltyCard }) {
  const completed = card.status === 'completed';
  return (
    <GlassPanel>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-56 flex-1">
          <div className="flex items-center gap-2">
            <h2 className="text-lg font-bold">{card.program_name}</h2>
            <span
              className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${
                completed ? 'bg-success/15 text-success' : 'bg-primary-soft/60 text-primary-strong'
              }`}
            >
              {completed ? 'Completed' : card.status}
            </span>
          </div>
          <p className="mt-1 text-sm text-foreground/70">
            {card.merchant_name} · cycle {card.cycle_number}
          </p>
          <div className="mt-3">
            <div className="mb-1 flex justify-between text-sm font-semibold">
              <span>
                {card.stamps_count} / {card.stamp_target ?? '?'} stamps
              </span>
              <span className="text-foreground/60">
                {card.stamp_target ? Math.round((card.stamps_count / card.stamp_target) * 100) : 0}%
              </span>
            </div>
            <ProgressBar count={card.stamps_count} target={card.stamp_target} />
          </div>
        </div>
        {card.status === 'active' || completed ? <CardQr card={card} /> : null}
      </div>
    </GlassPanel>
  );
}

export function CustomerCardsPage() {
  const queryClient = useQueryClient();
  const cards = useQuery({ queryKey: ['my-cards'], queryFn: getMyCards });
  const programs = useQuery({ queryKey: ['customer-programs'], queryFn: getCustomerPrograms });

  const enroll = useMutation({
    mutationFn: (programId: string) => enrollInProgram(programId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['my-cards'] });
      queryClient.invalidateQueries({ queryKey: ['customer-programs'] });
    },
  });

  const enrolledIds = new Set(cards.data?.results.map((c) => c.program) ?? []);
  const available = programs.data?.results.filter((p) => !enrolledIds.has(p.id)) ?? [];

  return (
    <div>
      <PageHeader title="My Cards" description="Your loyalty stamp cards." />

      <div className="flex flex-col gap-4">
        {cards.isPending && <p className="text-foreground/70">Loading cards…</p>}
        {cards.data?.results.length === 0 && (
          <GlassPanel>
            <p className="text-foreground/70">
              No cards yet — enroll in a program below to start earning stamps.
            </p>
          </GlassPanel>
        )}
        {cards.data?.results.map((card) => (
          <LoyaltyCardItem key={card.id} card={card} />
        ))}
      </div>

      {available.length > 0 && (
        <>
          <h2 className="mb-3 mt-8 text-lg font-bold">Available programs</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            {available.map((program) => (
              <GlassPanel key={program.id} className="flex flex-col">
                <h3 className="text-base font-bold">{program.name}</h3>
                <p className="mt-1 text-sm text-foreground/70">
                  {program.merchant_name}
                  {program.stamp_target ? ` · ${program.stamp_target} stamps` : ''}
                </p>
                <button
                  type="button"
                  onClick={() => enroll.mutate(program.id)}
                  disabled={enroll.isPending}
                  className="mt-3 rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
                >
                  Enroll
                </button>
              </GlassPanel>
            ))}
          </div>
        </>
      )}
      {enroll.isError && (
        <p role="alert" className="mt-3 text-sm font-semibold text-danger">
          {enroll.error instanceof Error ? enroll.error.message : 'Enrollment failed.'}
        </p>
      )}
    </div>
  );
}
