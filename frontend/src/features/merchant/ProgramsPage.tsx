import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';

import { getMerchantPrograms } from '../../api/loyalty';
import { apiFetch } from '../../api/client';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import type { MerchantProgram } from '../../types/api';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

function statusBadge(status: string) {
  const styles: Record<string, string> = {
    active: 'bg-success/15 text-success',
    draft: 'bg-warning/15 text-warning',
    paused: 'bg-warning/15 text-warning',
    archived: 'bg-foreground/10 text-foreground/60',
  };
  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${styles[status] ?? 'bg-foreground/10 text-foreground/60'}`}
    >
      {status}
    </span>
  );
}

function CreateProgramForm({ onCreated }: { onCreated: () => void }) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [stampTarget, setStampTarget] = useState(10);
  const [error, setError] = useState('');

  const mutation = useMutation({
    mutationFn: () =>
      apiFetch<MerchantProgram>('/api/v1/merchants/me/programs', {
        method: 'POST',
        body: JSON.stringify({
          name,
          description,
          stamp_target: stampTarget,
        }),
      }),
    onSuccess: () => {
      setName('');
      setDescription('');
      setStampTarget(10);
      onCreated();
    },
    onError: (err) => setError(err instanceof Error ? err.message : 'Failed to create program.'),
  });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    setError('');
    mutation.mutate();
  };

  return (
    <GlassPanel>
      <h2 className="text-lg font-bold">New program</h2>
      <form onSubmit={onSubmit} className="mt-4 flex flex-col gap-3">
        <label className="flex flex-col gap-1 text-sm font-semibold">
          Name
          <input
            required
            className={inputClass}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </label>
        <label className="flex flex-col gap-1 text-sm font-semibold">
          Description
          <textarea
            className={inputClass}
            rows={2}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </label>
        <label className="flex flex-col gap-1 text-sm font-semibold">
          Stamps required
          <input
            type="number"
            min={1}
            max={100}
            required
            className={inputClass}
            value={stampTarget}
            onChange={(e) => setStampTarget(Number(e.target.value))}
          />
        </label>
        {error && (
          <p role="alert" className="text-sm font-semibold text-danger">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={mutation.isPending}
          className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
        >
          {mutation.isPending ? 'Creating…' : 'Create draft'}
        </button>
      </form>
    </GlassPanel>
  );
}

export function MerchantProgramsPage() {
  const queryClient = useQueryClient();
  const programs = useQuery({ queryKey: ['merchant-programs'], queryFn: getMerchantPrograms });

  const publish = useMutation({
    mutationFn: (programId: string) =>
      apiFetch<MerchantProgram>(`/api/v1/merchants/me/programs/${programId}/publish`, {
        method: 'POST',
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['merchant-programs'] }),
  });

  return (
    <div>
      <PageHeader
        title="Loyalty programs"
        description="Create and publish stamp card programs."
      />
      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <div className="flex flex-col gap-4">
          {programs.isPending && <p className="text-foreground/70">Loading…</p>}
          {programs.data?.results.length === 0 && (
            <GlassPanel>
              <p className="text-foreground/70">No programs yet. Create your first one.</p>
            </GlassPanel>
          )}
          {programs.data?.results.map((program) => (
            <GlassPanel key={program.id} className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-lg font-bold">{program.name}</h2>
                  {statusBadge(program.status)}
                </div>
                <p className="mt-1 text-sm text-foreground/70">
                  {program.description || 'No description'}
                </p>
                <p className="mt-1 text-xs font-semibold text-foreground/50">
                  {program.current_version
                    ? `v${program.current_version.version} · ${program.current_version.stamp_target} stamps`
                    : 'No published version'}
                </p>
              </div>
              {program.status === 'draft' && (
                <button
                  type="button"
                  onClick={() => publish.mutate(program.id)}
                  disabled={publish.isPending}
                  className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
                >
                  Publish
                </button>
              )}
            </GlassPanel>
          ))}
        </div>
        <CreateProgramForm
          onCreated={() => queryClient.invalidateQueries({ queryKey: ['merchant-programs'] })}
        />
      </div>
    </div>
  );
}
