import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';

import { acceptInvite } from '../../api/security';
import { GlassPanel } from '../../components/ui/GlassPanel';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

export function AcceptInvitePage() {
  const [params] = useSearchParams();
  const token = params.get('token') ?? '';
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [password, setPassword] = useState('');
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [error, setError] = useState('');

  const mutation = useMutation({
    mutationFn: () =>
      acceptInvite(token, {
        password: password || undefined,
        first_name: firstName || undefined,
        last_name: lastName || undefined,
      }),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['me'] });
      await queryClient.invalidateQueries({ queryKey: ['merchant-me'] });
      navigate('/app');
    },
    onError: (err) =>
      setError(err instanceof Error ? err.message : 'Could not accept invitation.'),
  });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    setError('');
    mutation.mutate();
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-surface px-6">
      <GlassPanel className="w-full max-w-md">
        <h1 className="text-2xl font-bold">Accept invitation</h1>
        <p className="mt-1 text-sm text-foreground/70">
          Join a merchant team. If this is a new account, choose a password.
        </p>
        {!token && (
          <p role="alert" className="mt-4 text-sm font-semibold text-danger">
            Missing invite token. Open the full invitation link.
          </p>
        )}
        <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-4">
          <div className="grid grid-cols-2 gap-3">
            <label className="flex flex-col gap-1 text-sm font-semibold">
              First name
              <input
                className={inputClass}
                value={firstName}
                onChange={(e) => setFirstName(e.target.value)}
              />
            </label>
            <label className="flex flex-col gap-1 text-sm font-semibold">
              Last name
              <input
                className={inputClass}
                value={lastName}
                onChange={(e) => setLastName(e.target.value)}
              />
            </label>
          </div>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Password (new accounts only)
            <input
              type="password"
              minLength={12}
              autoComplete="new-password"
              className={inputClass}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          {error && (
            <p role="alert" className="text-sm font-semibold text-danger">
              {error}
            </p>
          )}
          <button
            type="submit"
            disabled={mutation.isPending || !token}
            className="rounded-md bg-primary px-4 py-2.5 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
          >
            {mutation.isPending ? 'Accepting…' : 'Accept invite'}
          </button>
        </form>
        <p className="mt-4 text-sm text-foreground/70">
          <Link to="/login" className="font-semibold text-primary-strong underline">
            Sign in instead
          </Link>
        </p>
      </GlassPanel>
    </main>
  );
}
