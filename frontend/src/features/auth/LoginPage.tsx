import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { login } from '../../api/auth';
import { GlassPanel } from '../../components/ui/GlassPanel';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

export function LoginPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const mutation = useMutation({
    mutationFn: () => login(email, password),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['me'] });
      await queryClient.invalidateQueries({ queryKey: ['merchant-me'] });
      navigate('/app');
    },
    onError: () => setError('Invalid email or password.'),
  });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    setError('');
    mutation.mutate();
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-surface px-6">
      <GlassPanel className="w-full max-w-md">
        <h1 className="text-2xl font-bold">Sign in</h1>
        <p className="mt-1 text-sm text-foreground/70">
          Access your loyalty dashboard or customer cards.
        </p>
        <form onSubmit={onSubmit} className="mt-6 flex flex-col gap-4">
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Email
            <input
              type="email"
              required
              autoComplete="email"
              className={inputClass}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Password
            <input
              type="password"
              required
              autoComplete="current-password"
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
            disabled={mutation.isPending}
            className="rounded-md bg-primary px-4 py-2.5 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
          >
            {mutation.isPending ? 'Signing in…' : 'Sign in'}
          </button>
        </form>
        <p className="mt-4 text-sm text-foreground/70">
          No account?{' '}
          <Link to="/register" className="font-semibold text-primary-strong underline">
            Create one
          </Link>
        </p>
      </GlassPanel>
    </main>
  );
}
