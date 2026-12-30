import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';

import { apiFetch } from '../../api/client';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import { useSession } from '../../auth/session';
import type { Merchant } from '../../types/api';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

export function SettingsPage() {
  const { merchant } = useSession();
  const queryClient = useQueryClient();
  const [saved, setSaved] = useState(false);

  const [form, setForm] = useState({
    display_name: merchant?.display_name ?? '',
    legal_name: merchant?.legal_name ?? '',
    email: merchant?.email ?? '',
    phone: merchant?.phone ?? '',
    website: merchant?.website ?? '',
    timezone: merchant?.timezone ?? 'Africa/Douala',
    country: merchant?.country ?? 'CM',
  });

  const save = useMutation({
    mutationFn: () =>
      apiFetch<Merchant>('/api/v1/merchants/me', {
        method: 'PATCH',
        body: JSON.stringify(form),
      }),
    onSuccess: () => {
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
      queryClient.invalidateQueries({ queryKey: ['merchant-me'] });
    },
  });

  if (!merchant) {
    return (
      <GlassPanel>
        <p className="text-foreground/70">No merchant profile found.</p>
      </GlassPanel>
    );
  }

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    save.mutate();
  };

  return (
    <div className="max-w-xl">
      <PageHeader title="Settings" description="Merchant profile details." />
      <GlassPanel>
        <form onSubmit={onSubmit} className="flex flex-col gap-4">
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Display name
            <input
              required
              className={inputClass}
              value={form.display_name}
              onChange={(e) => setForm({ ...form, display_name: e.target.value })}
            />
          </label>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Legal name
            <input
              className={inputClass}
              value={form.legal_name}
              onChange={(e) => setForm({ ...form, legal_name: e.target.value })}
            />
          </label>
          <div className="grid grid-cols-2 gap-3">
            <label className="flex flex-col gap-1 text-sm font-semibold">
              Email
              <input
                type="email"
                className={inputClass}
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
            </label>
            <label className="flex flex-col gap-1 text-sm font-semibold">
              Phone
              <input
                type="tel"
                className={inputClass}
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
            </label>
          </div>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Website
            <input
              type="url"
              className={inputClass}
              value={form.website}
              onChange={(e) => setForm({ ...form, website: e.target.value })}
            />
          </label>
          <div className="grid grid-cols-2 gap-3">
            <label className="flex flex-col gap-1 text-sm font-semibold">
              Timezone
              <input
                className={inputClass}
                value={form.timezone}
                onChange={(e) => setForm({ ...form, timezone: e.target.value })}
              />
            </label>
            <label className="flex flex-col gap-1 text-sm font-semibold">
              Country
              <input
                maxLength={2}
                className={inputClass}
                value={form.country}
                onChange={(e) => setForm({ ...form, country: e.target.value })}
              />
            </label>
          </div>
          <p className="text-xs text-foreground/50">
            Slug: {merchant.slug} (cannot be changed)
          </p>
          {save.isError && (
            <p role="alert" className="text-sm font-semibold text-danger">
              {save.error instanceof Error ? save.error.message : 'Save failed.'}
            </p>
          )}
          <div className="flex items-center gap-3">
            <button
              type="submit"
              disabled={save.isPending}
              className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
            >
              {save.isPending ? 'Saving…' : 'Save changes'}
            </button>
            {saved && <span className="text-sm font-semibold text-success">Saved</span>}
          </div>
        </form>
      </GlassPanel>
    </div>
  );
}
