import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';

import {
  getLocations,
  getStaff,
  inviteStaff,
  updateStaffProfile,
} from '../../api/merchants';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import type { StaffMember } from '../../types/api';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

function InviteForm({ onInvited }: { onInvited: (token: string) => void }) {
  const [email, setEmail] = useState('');
  const [role, setRole] = useState<'staff' | 'admin'>('staff');
  const [error, setError] = useState('');

  const mutation = useMutation({
    mutationFn: () => inviteStaff(email, role),
    onSuccess: (data) => {
      setEmail('');
      onInvited(data.invite_token);
    },
    onError: (err) => setError(err instanceof Error ? err.message : 'Invite failed.'),
  });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    setError('');
    mutation.mutate();
  };

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-3">
      <label className="flex flex-col gap-1 text-sm font-semibold">
        Email
        <input
          type="email"
          required
          className={inputClass}
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
      </label>
      <label className="flex flex-col gap-1 text-sm font-semibold">
        Role
        <select
          className={inputClass}
          value={role}
          onChange={(e) => setRole(e.target.value as 'staff' | 'admin')}
        >
          <option value="staff">Staff</option>
          <option value="admin">Admin</option>
        </select>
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
        {mutation.isPending ? 'Sending…' : 'Send invite'}
      </button>
    </form>
  );
}

function CapabilityEditor({ member }: { member: StaffMember }) {
  const queryClient = useQueryClient();
  const locations = useQuery({ queryKey: ['locations'], queryFn: getLocations });
  const profile = member.profile;
  const [canScan, setCanScan] = useState(profile?.can_scan ?? false);
  const [canRedeem, setCanRedeem] = useState(profile?.can_redeem ?? false);
  const [canView, setCanView] = useState(profile?.can_view_transactions ?? false);
  const [allLocations, setAllLocations] = useState(profile?.has_all_locations ?? true);
  const [selectedLocations, setSelectedLocations] = useState<string[]>(
    profile?.location_ids ?? [],
  );
  const [isActive, setIsActive] = useState(profile?.is_active ?? true);
  const [saved, setSaved] = useState(false);

  const save = useMutation({
    mutationFn: () =>
      updateStaffProfile(member.id, {
        can_scan: canScan,
        can_redeem: canRedeem,
        can_view_transactions: canView,
        has_all_locations: allLocations,
        is_active: isActive,
        location_ids: allLocations ? [] : selectedLocations,
      }),
    onSuccess: () => {
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
      queryClient.invalidateQueries({ queryKey: ['staff'] });
    },
  });

  const toggleLocation = (id: string) => {
    setSelectedLocations((prev) =>
      prev.includes(id) ? prev.filter((l) => l !== id) : [...prev, id],
    );
  };

  return (
    <div className="mt-3 flex flex-col gap-3 border-t border-border/20 pt-3">
      <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
        {(
          [
            ['can_scan', 'Can scan', canScan, setCanScan],
            ['can_redeem', 'Can redeem', canRedeem, setCanRedeem],
            ['view', 'View transactions', canView, setCanView],
          ] as const
        ).map(([key, label, checked, setter]) => (
          <label key={key} className="flex items-center gap-2 text-sm font-semibold">
            <input
              type="checkbox"
              checked={checked}
              onChange={(e) => setter(e.target.checked)}
              className="h-4 w-4 accent-primary"
            />
            {label}
          </label>
        ))}
      </div>
      <label className="flex items-center gap-2 text-sm font-semibold">
        <input
          type="checkbox"
          checked={allLocations}
          onChange={(e) => setAllLocations(e.target.checked)}
          className="h-4 w-4 accent-primary"
        />
        All locations
      </label>
      {!allLocations && (
        <div className="flex flex-col gap-1">
          {locations.data?.results.map((location) => (
            <label key={location.id} className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={selectedLocations.includes(location.id)}
                onChange={() => toggleLocation(location.id)}
                className="h-4 w-4 accent-primary"
              />
              {location.name}
            </label>
          ))}
        </div>
      )}
      <label className="flex items-center gap-2 text-sm font-semibold">
        <input
          type="checkbox"
          checked={isActive}
          onChange={(e) => setIsActive(e.target.checked)}
          className="h-4 w-4 accent-primary"
        />
        Profile active
      </label>
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={() => save.mutate()}
          disabled={save.isPending}
          className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
        >
          {save.isPending ? 'Saving…' : 'Save permissions'}
        </button>
        {saved && <span className="text-sm font-semibold text-success">Saved</span>}
      </div>
    </div>
  );
}

function StaffMemberCard({ member }: { member: StaffMember }) {
  const [expanded, setExpanded] = useState(false);
  const displayName =
    [member.first_name, member.last_name].filter(Boolean).join(' ') || member.email;

  return (
    <GlassPanel>
      <button
        type="button"
        onClick={() => setExpanded((v) => !v)}
        className="flex w-full flex-wrap items-center justify-between gap-2 text-left"
        aria-expanded={expanded}
      >
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold">{displayName}</h2>
            <span className="inline-flex rounded-full bg-primary-soft/60 px-2.5 py-0.5 text-xs font-bold text-primary-strong">
              {member.role}
            </span>
            <span className="inline-flex rounded-full bg-foreground/10 px-2.5 py-0.5 text-xs font-bold text-foreground/60">
              {member.status}
            </span>
          </div>
          <p className="mt-1 text-sm text-foreground/70">{member.email}</p>
        </div>
        <span className="text-sm font-semibold text-primary-strong">
          {expanded ? 'Hide' : 'Permissions'}
        </span>
      </button>
      {expanded && member.role === 'staff' && <CapabilityEditor member={member} />}
      {expanded && member.role !== 'staff' && (
        <p className="mt-3 text-sm text-foreground/60">
          Admins and owners have full access and do not need a staff profile.
        </p>
      )}
    </GlassPanel>
  );
}

export function TeamPage() {
  const queryClient = useQueryClient();
  const staff = useQuery({ queryKey: ['staff'], queryFn: getStaff });
  const [inviteToken, setInviteToken] = useState('');

  return (
    <div>
      <PageHeader title="Team" description="Staff members and their permissions." />
      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <div className="flex flex-col gap-3">
          {staff.isPending && <p className="text-foreground/70">Loading…</p>}
          {staff.data?.results.map((member) => (
            <StaffMemberCard key={member.id} member={member} />
          ))}
        </div>
        <div className="flex flex-col gap-4">
          <GlassPanel>
            <h2 className="text-lg font-bold">Invite member</h2>
            <div className="mt-4">
              <InviteForm
                onInvited={(token) => {
                  setInviteToken(token);
                  queryClient.invalidateQueries({ queryKey: ['staff'] });
                }}
              />
            </div>
            {inviteToken && (
              <div className="mt-4 rounded-md border border-warning/40 bg-warning/10 p-3">
                <p className="text-sm font-semibold text-foreground">
                  Share this invite link with the new member (valid 7 days):
                </p>
                <code className="mt-2 block break-all rounded bg-white/70 p-2 text-xs">
                  {`${window.location.origin}/invite/accept?token=${inviteToken}`}
                </code>
              </div>
            )}
          </GlassPanel>
        </div>
      </div>
    </div>
  );
}
