import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { registerCustomer, registerMerchant } from '../../api/auth';
import { GlassPanel } from '../../components/ui/GlassPanel';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

type Mode = 'customer' | 'merchant';

export function RegisterPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [mode, setMode] = useState<Mode>('customer');
  const [error, setError] = useState('');

  const [customer, setCustomer] = useState({
    email: '',
    password: '',
    first_name: '',
    last_name: '',
    phone: '',
  });
  const [merchant, setMerchant] = useState({
    business_name: '',
    slug: '',
    owner_email: '',
    owner_password: '',
    phone: '',
    country: 'CM',
  });

  const mutation = useMutation({
    mutationFn: () =>
      mode === 'customer'
        ? registerCustomer(customer)
        : registerMerchant(merchant),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['me'] });
      await queryClient.invalidateQueries({ queryKey: ['merchant-me'] });
      navigate('/app');
    },
    onError: (err) =>
      setError(err instanceof Error ? err.message : 'Registration failed.'),
  });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    setError('');
    mutation.mutate();
  };

  const slugify = (value: string) =>
    value
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-+|-+$/g, '');

  return (
    <main className="flex min-h-screen items-center justify-center bg-surface px-6 py-10">
      <GlassPanel className="w-full max-w-md">
        <h1 className="text-2xl font-bold">Create account</h1>
        <div className="mt-4 flex gap-2" role="tablist" aria-label="Account type">
          {(['customer', 'merchant'] as const).map((m) => (
            <button
              key={m}
              type="button"
              role="tab"
              aria-selected={mode === m}
              onClick={() => setMode(m)}
              className={`rounded-md px-3 py-1.5 text-sm font-bold transition-colors ${
                mode === m ? 'bg-primary text-white' : 'bg-primary-soft/60 text-foreground/80'
              }`}
            >
              {m === 'customer' ? 'Customer' : 'Merchant'}
            </button>
          ))}
        </div>

        <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-4">
          {mode === 'customer' ? (
            <>
              <div className="grid grid-cols-2 gap-3">
                <label className="flex flex-col gap-1 text-sm font-semibold">
                  First name
                  <input
                    className={inputClass}
                    value={customer.first_name}
                    onChange={(e) => setCustomer({ ...customer, first_name: e.target.value })}
                  />
                </label>
                <label className="flex flex-col gap-1 text-sm font-semibold">
                  Last name
                  <input
                    className={inputClass}
                    value={customer.last_name}
                    onChange={(e) => setCustomer({ ...customer, last_name: e.target.value })}
                  />
                </label>
              </div>
              <label className="flex flex-col gap-1 text-sm font-semibold">
                Email
                <input
                  type="email"
                  required
                  autoComplete="email"
                  className={inputClass}
                  value={customer.email}
                  onChange={(e) => setCustomer({ ...customer, email: e.target.value })}
                />
              </label>
              <label className="flex flex-col gap-1 text-sm font-semibold">
                Phone
                <input
                  type="tel"
                  className={inputClass}
                  value={customer.phone}
                  onChange={(e) => setCustomer({ ...customer, phone: e.target.value })}
                />
              </label>
              <label className="flex flex-col gap-1 text-sm font-semibold">
                Password
                <input
                  type="password"
                  required
                  minLength={12}
                  autoComplete="new-password"
                  className={inputClass}
                  value={customer.password}
                  onChange={(e) => setCustomer({ ...customer, password: e.target.value })}
                />
              </label>
            </>
          ) : (
            <>
              <label className="flex flex-col gap-1 text-sm font-semibold">
                Business name
                <input
                  required
                  className={inputClass}
                  value={merchant.business_name}
                  onChange={(e) =>
                    setMerchant({
                      ...merchant,
                      business_name: e.target.value,
                      slug: slugify(e.target.value),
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
                  value={merchant.slug}
                  onChange={(e) => setMerchant({ ...merchant, slug: e.target.value })}
                />
              </label>
              <label className="flex flex-col gap-1 text-sm font-semibold">
                Owner email
                <input
                  type="email"
                  required
                  autoComplete="email"
                  className={inputClass}
                  value={merchant.owner_email}
                  onChange={(e) => setMerchant({ ...merchant, owner_email: e.target.value })}
                />
              </label>
              <label className="flex flex-col gap-1 text-sm font-semibold">
                Password
                <input
                  type="password"
                  required
                  minLength={12}
                  autoComplete="new-password"
                  className={inputClass}
                  value={merchant.owner_password}
                  onChange={(e) => setMerchant({ ...merchant, owner_password: e.target.value })}
                />
              </label>
              <div className="grid grid-cols-2 gap-3">
                <label className="flex flex-col gap-1 text-sm font-semibold">
                  Phone
                  <input
                    type="tel"
                    className={inputClass}
                    value={merchant.phone}
                    onChange={(e) => setMerchant({ ...merchant, phone: e.target.value })}
                  />
                </label>
                <label className="flex flex-col gap-1 text-sm font-semibold">
                  Country
                  <input
                    maxLength={2}
                    className={inputClass}
                    value={merchant.country}
                    onChange={(e) => setMerchant({ ...merchant, country: e.target.value })}
                  />
                </label>
              </div>
            </>
          )}

          {error && (
            <p role="alert" className="text-sm font-semibold text-danger">
              {error}
            </p>
          )}
          <button
            type="submit"
            disabled={mutation.isPending}
            className="rounded-md bg-primary px-4 py-2.5 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
          >
            {mutation.isPending ? 'Creating…' : 'Create account'}
          </button>
        </form>
        <p className="mt-4 text-sm text-foreground/70">
          Already registered?{' '}
          <Link to="/login" className="font-semibold text-primary-strong underline">
            Sign in
          </Link>
        </p>
      </GlassPanel>
    </main>
  );
}
