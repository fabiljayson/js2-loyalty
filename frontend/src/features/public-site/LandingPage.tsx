import type { UseQueryResult } from '@tanstack/react-query';
import { useQuery } from '@tanstack/react-query';

import { Link } from 'react-router-dom';

import { getHealth } from '../../api/health';
import type { HealthResponse } from '../../types/api';
import { GlassPanel } from '../../components/ui/GlassPanel';

type HealthQuery = UseQueryResult<HealthResponse, Error>;

function healthLabel(query: HealthQuery) {
  if (query.isPending) return 'Checking backend…';
  if (query.isError) return 'Backend unavailable';
  return query.data?.status === 'ok' ? 'Backend connected' : 'Backend status unknown';
}

export function LandingPage() {
  const health = useQuery({ queryKey: ['health'], queryFn: getHealth, retry: false });

  return (
    <main className="min-h-screen bg-surface text-foreground">
      <section className="mx-auto flex min-h-screen max-w-5xl flex-col justify-center gap-8 px-6 py-16">
        <GlassPanel className="max-w-2xl">
          <p className="text-sm font-semibold uppercase tracking-wide text-primary-strong">
            JS2 Tech
          </p>
          <h1 className="mt-3 text-4xl font-bold sm:text-5xl">JS2 Loyalty</h1>
          <p className="mt-4 text-lg text-foreground/80">
            Digital loyalty programs for Yaoundé merchants.
          </p>
          <div className="mt-6 flex flex-wrap items-center gap-3" role="status" aria-live="polite">
            <span className="inline-flex items-center rounded-full border border-border/30 bg-surface-muted px-3 py-1 text-sm font-semibold">
              {healthLabel(health)}
            </span>
            <Link
              to="/login"
              className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong"
            >
              Sign in
            </Link>
            <Link
              to="/register"
              className="rounded-md border border-border/40 px-4 py-2 text-sm font-bold text-foreground/80 transition-colors hover:bg-primary-soft/60"
            >
              Create account
            </Link>
          </div>
        </GlassPanel>
      </section>
    </main>
  );
}
