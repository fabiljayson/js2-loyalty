import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';

import {
  getLocations,
  createLocation,
  updateLocation,
  deleteLocation,
} from '../../api/merchants';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import type { MerchantLocation } from '../../types/api';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

const slugify = (value: string) =>
  value
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');

type LocationForm = {
  name: string;
  slug: string;
  address: string;
  city: string;
  phone: string;
  is_primary: boolean;
};

const emptyForm: LocationForm = {
  name: '',
  slug: '',
  address: '',
  city: '',
  phone: '',
  is_primary: false,
};

function LocationFormPanel({
  initial,
  onSubmit,
  onCancel,
  pending,
  error,
}: {
  initial?: MerchantLocation;
  onSubmit: (form: LocationForm) => void;
  onCancel?: () => void;
  pending: boolean;
  error: string;
}) {
  const [form, setForm] = useState<LocationForm>(() =>
    initial
      ? {
          name: initial.name,
          slug: initial.slug,
          address: initial.address,
          city: initial.city,
          phone: initial.phone,
          is_primary: initial.is_primary,
        }
      : emptyForm,
  );

  const submit = (event: FormEvent) => {
    event.preventDefault();
    onSubmit(form);
  };

  return (
    <form onSubmit={submit} className="flex flex-col gap-3">
      <div className="grid grid-cols-2 gap-3">
        <label className="flex flex-col gap-1 text-sm font-semibold">
          Name
          <input
            required
            className={inputClass}
            value={form.name}
            onChange={(e) =>
              setForm({
                ...form,
                name: e.target.value,
                slug: initial ? form.slug : slugify(e.target.value),
              })
            }
          />
        </label>
        <label className="flex flex-col gap-1 text-sm font-semibold">
          Slug
          <input
            required
            pattern="[a-z0-9-]+"
            className={inputClass}
            value={form.slug}
            onChange={(e) => setForm({ ...form, slug: e.target.value })}
          />
        </label>
      </div>
      <label className="flex flex-col gap-1 text-sm font-semibold">
        Address
        <input
          className={inputClass}
          value={form.address}
          onChange={(e) => setForm({ ...form, address: e.target.value })}
        />
      </label>
      <div className="grid grid-cols-2 gap-3">
        <label className="flex flex-col gap-1 text-sm font-semibold">
          City
          <input
            className={inputClass}
            value={form.city}
            onChange={(e) => setForm({ ...form, city: e.target.value })}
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
      <label className="flex items-center gap-2 text-sm font-semibold">
        <input
          type="checkbox"
          checked={form.is_primary}
          onChange={(e) => setForm({ ...form, is_primary: e.target.checked })}
          className="h-4 w-4 accent-primary"
        />
        Primary location
      </label>
      {error && (
        <p role="alert" className="text-sm font-semibold text-danger">
          {error}
        </p>
      )}
      <div className="flex gap-2">
        <button
          type="submit"
          disabled={pending}
          className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
        >
          {pending ? 'Saving…' : initial ? 'Save changes' : 'Add location'}
        </button>
        {onCancel && (
          <button
            type="button"
            onClick={onCancel}
            className="rounded-md border border-border/40 px-4 py-2 text-sm font-bold text-foreground/80 hover:bg-primary-soft/60"
          >
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}

export function LocationsPage() {
  const queryClient = useQueryClient();
  const locations = useQuery({ queryKey: ['locations'], queryFn: getLocations });
  const [editingId, setEditingId] = useState<string | null>(null);
  const [showCreate, setShowCreate] = useState(false);
  const [formError, setFormError] = useState('');

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ['locations'] });

  const create = useMutation({
    mutationFn: (form: LocationForm) =>
      createLocation({
        name: form.name,
        slug: form.slug,
        address: form.address,
        city: form.city,
        phone: form.phone,
        is_primary: form.is_primary,
      }),
    onSuccess: () => {
      setShowCreate(false);
      setFormError('');
      invalidate();
    },
    onError: (err) => setFormError(err instanceof Error ? err.message : 'Failed to create.'),
  });

  const update = useMutation({
    mutationFn: ({ id, form }: { id: string; form: LocationForm }) =>
      updateLocation(id, {
        name: form.name,
        slug: form.slug,
        address: form.address,
        city: form.city,
        phone: form.phone,
        is_primary: form.is_primary,
      }),
    onSuccess: () => {
      setEditingId(null);
      setFormError('');
      invalidate();
    },
    onError: (err) => setFormError(err instanceof Error ? err.message : 'Failed to update.'),
  });

  const remove = useMutation({
    mutationFn: (id: string) => deleteLocation(id),
    onSuccess: invalidate,
  });

  return (
    <div>
      <PageHeader title="Locations" description="Stores and branches for your merchant." />
      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <div className="flex flex-col gap-3">
          {locations.isPending && <p className="text-foreground/70">Loading…</p>}
          {locations.data?.results.length === 0 && (
            <GlassPanel>
              <p className="text-foreground/70">No locations yet.</p>
            </GlassPanel>
          )}
          {locations.data?.results.map((location) =>
            editingId === location.id ? (
              <GlassPanel key={location.id}>
                <LocationFormPanel
                  initial={location}
                  pending={update.isPending}
                  error={formError}
                  onCancel={() => {
                    setEditingId(null);
                    setFormError('');
                  }}
                  onSubmit={(form) => update.mutate({ id: location.id, form })}
                />
              </GlassPanel>
            ) : (
              <GlassPanel key={location.id} className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="text-base font-bold">{location.name}</h2>
                    {location.is_primary && (
                      <span className="inline-flex rounded-full bg-primary-soft/60 px-2.5 py-0.5 text-xs font-bold text-primary-strong">
                        primary
                      </span>
                    )}
                    <span className="inline-flex rounded-full bg-foreground/10 px-2.5 py-0.5 text-xs font-bold text-foreground/60">
                      {location.status}
                    </span>
                  </div>
                  <p className="mt-1 text-sm text-foreground/70">
                    {[location.address, location.city, location.phone].filter(Boolean).join(' · ') ||
                      'No details'}
                  </p>
                </div>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      setEditingId(location.id);
                      setFormError('');
                    }}
                    className="rounded-md border border-border/40 px-3 py-1.5 text-xs font-bold text-foreground/80 hover:bg-primary-soft/60"
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    onClick={() => remove.mutate(location.id)}
                    className="rounded-md border border-danger/40 px-3 py-1.5 text-xs font-bold text-danger hover:bg-danger/10"
                  >
                    Delete
                  </button>
                </div>
              </GlassPanel>
            ),
          )}
        </div>
        <GlassPanel className="h-fit">
          <h2 className="text-lg font-bold">{showCreate ? 'Edit' : 'Add location'}</h2>
          {showCreate ? (
            <div className="mt-4">
              <LocationFormPanel
                pending={create.isPending}
                error={formError}
                onCancel={() => {
                  setShowCreate(false);
                  setFormError('');
                }}
                onSubmit={(form) => create.mutate(form)}
              />
            </div>
          ) : (
            <button
              type="button"
              onClick={() => setShowCreate(true)}
              className="mt-4 w-full rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong"
            >
              Add location
            </button>
          )}
        </GlassPanel>
      </div>
    </div>
  );
}
