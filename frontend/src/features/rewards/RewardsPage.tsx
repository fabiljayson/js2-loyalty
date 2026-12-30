import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';

import { createRewardDefinition, getMerchantRewardDefinitions, getMyRewards } from '../../api/rewards';
import { getMerchantPrograms } from '../../api/loyalty';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import { useSession } from '../../auth/session';
import type { Reward, RewardDefinition } from '../../types/api';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

function rewardStatusBadge(status: string) {
  const styles: Record<string, string> = {
    unlocked: 'bg-primary-soft/60 text-primary-strong',
    redeemed: 'bg-success/15 text-success',
    expired: 'bg-foreground/10 text-foreground/60',
    locked: 'bg-foreground/10 text-foreground/60',
    cancelled: 'bg-foreground/10 text-foreground/60',
  };
  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${styles[status] ?? 'bg-foreground/10 text-foreground/60'}`}
    >
      {status}
    </span>
  );
}

function CustomerRewards() {
  const rewards = useQuery({ queryKey: ['my-rewards'], queryFn: getMyRewards });

  return (
    <div className="flex flex-col gap-3">
      {rewards.isPending && <p className="text-foreground/70">Loading rewards…</p>}
      {rewards.data?.results.length === 0 && (
        <GlassPanel>
          <p className="text-foreground/70">
            No rewards yet — complete a stamp card to unlock one.
          </p>
        </GlassPanel>
      )}
      {rewards.data?.results.map((reward: Reward) => (
        <GlassPanel key={reward.id}>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-base font-bold">{reward.definition_name}</h2>
                {rewardStatusBadge(reward.status)}
              </div>
              <p className="mt-1 text-sm text-foreground/70">
                {reward.program_name} · {reward.merchant_name}
                {reward.value ? ` · value ${reward.value}` : ''}
              </p>
              {reward.expires_at && reward.status === 'unlocked' && (
                <p className="mt-1 text-xs font-semibold text-warning">
                  Expires {new Date(reward.expires_at).toLocaleDateString()}
                </p>
              )}
            </div>
          </div>
        </GlassPanel>
      ))}
    </div>
  );
}

function CreateDefinitionForm({ onCreated }: { onCreated: () => void }) {
  const programs = useQuery({ queryKey: ['merchant-programs'], queryFn: getMerchantPrograms });
  const published = programs.data?.results.filter((p) => p.current_version) ?? [];
  const [programId, setProgramId] = useState('');
  const [name, setName] = useState('');
  const [rewardType, setRewardType] = useState('discount');
  const [value, setValue] = useState('');
  const [validityDays, setValidityDays] = useState('');
  const [error, setError] = useState('');

  const mutation = useMutation({
    mutationFn: () =>
      createRewardDefinition({
        program_id: programId,
        name,
        reward_type: rewardType,
        value: value ? Number(value) : null,
        validity_days: validityDays ? Number(validityDays) : null,
      }),
    onSuccess: () => {
      setName('');
      setValue('');
      setValidityDays('');
      onCreated();
    },
    onError: (err) => setError(err instanceof Error ? err.message : 'Failed to create reward.'),
  });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    setError('');
    mutation.mutate();
  };

  return (
    <GlassPanel>
      <h2 className="text-lg font-bold">New reward</h2>
      <form onSubmit={onSubmit} className="mt-4 flex flex-col gap-3">
        <label className="flex flex-col gap-1 text-sm font-semibold">
          Program
          <select
            required
            className={inputClass}
            value={programId}
            onChange={(e) => setProgramId(e.target.value)}
          >
            <option value="">Select a published program…</option>
            {published.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm font-semibold">
          Name
          <input
            required
            className={inputClass}
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Free coffee"
          />
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Type
            <select
              className={inputClass}
              value={rewardType}
              onChange={(e) => setRewardType(e.target.value)}
            >
              <option value="discount">Discount</option>
              <option value="free_item">Free item</option>
              <option value="voucher">Voucher</option>
            </select>
          </label>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Value
            <input
              type="number"
              min="0"
              step="0.01"
              className={inputClass}
              value={value}
              onChange={(e) => setValue(e.target.value)}
            />
          </label>
        </div>
        <label className="flex flex-col gap-1 text-sm font-semibold">
          Validity (days, optional)
          <input
            type="number"
            min="1"
            className={inputClass}
            value={validityDays}
            onChange={(e) => setValidityDays(e.target.value)}
          />
        </label>
        {error && (
          <p role="alert" className="text-sm font-semibold text-danger">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={mutation.isPending || published.length === 0}
          className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
        >
          {mutation.isPending ? 'Creating…' : 'Create reward'}
        </button>
      </form>
    </GlassPanel>
  );
}

function MerchantRewards() {
  const queryClient = useQueryClient();
  const definitions = useQuery({
    queryKey: ['merchant-rewards'],
    queryFn: getMerchantRewardDefinitions,
  });

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
      <div className="flex flex-col gap-3">
        {definitions.isPending && <p className="text-foreground/70">Loading…</p>}
        {definitions.data?.results.length === 0 && (
          <GlassPanel>
            <p className="text-foreground/70">No reward definitions yet.</p>
          </GlassPanel>
        )}
        {definitions.data?.results.map((def: RewardDefinition) => (
          <GlassPanel key={def.id}>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-base font-bold">{def.name}</h2>
                  <span
                    className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${
                      def.is_active ? 'bg-success/15 text-success' : 'bg-foreground/10 text-foreground/60'
                    }`}
                  >
                    {def.is_active ? 'active' : 'inactive'}
                  </span>
                </div>
                <p className="mt-1 text-sm text-foreground/70">
                  {def.program_name} · {def.reward_type.replace('_', ' ')}
                  {def.value ? ` · ${def.value}` : ''}
                  {def.validity_days ? ` · ${def.validity_days}d validity` : ''}
                </p>
              </div>
            </div>
          </GlassPanel>
        ))}
      </div>
      <CreateDefinitionForm
        onCreated={() => queryClient.invalidateQueries({ queryKey: ['merchant-rewards'] })}
      />
    </div>
  );
}

export function RewardsPage() {
  const { isMerchantAdmin } = useSession();
  return (
    <div>
      <PageHeader
        title="Rewards"
        description={
          isMerchantAdmin
            ? 'Reward definitions unlocked when cards complete.'
            : 'Rewards you have unlocked.'
        }
      />
      {isMerchantAdmin ? <MerchantRewards /> : <CustomerRewards />}
    </div>
  );
}
