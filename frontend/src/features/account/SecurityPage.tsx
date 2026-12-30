import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useState, type FormEvent } from 'react';

import {
  changePassword,
  twoFactorDisable,
  twoFactorEnable,
  twoFactorSetup,
} from '../../api/security';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import { useSession } from '../../auth/session';

const inputClass =
  'w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold text-foreground placeholder:font-normal placeholder:text-foreground/50';

function PasswordSection() {
  const [current, setCurrent] = useState('');
  const [next, setNext] = useState('');
  const [confirm, setConfirm] = useState('');
  const [error, setError] = useState('');
  const [done, setDone] = useState(false);

  const mutation = useMutation({
    mutationFn: () => changePassword(current, next),
    onSuccess: () => {
      setDone(true);
      setCurrent('');
      setNext('');
      setConfirm('');
      setTimeout(() => setDone(false), 3000);
    },
    onError: (err) => setError(err instanceof Error ? err.message : 'Failed.'),
  });

  const onSubmit = (event: FormEvent) => {
    event.preventDefault();
    setError('');
    if (next !== confirm) {
      setError('New passwords do not match.');
      return;
    }
    mutation.mutate();
  };

  return (
    <GlassPanel>
      <h2 className="text-lg font-bold">Change password</h2>
      <form onSubmit={onSubmit} className="mt-4 flex flex-col gap-3">
        <input
          type="password"
          required
          autoComplete="current-password"
          placeholder="Current password"
          className={inputClass}
          value={current}
          onChange={(e) => setCurrent(e.target.value)}
        />
        <input
          type="password"
          required
          minLength={12}
          autoComplete="new-password"
          placeholder="New password (min 12 chars)"
          className={inputClass}
          value={next}
          onChange={(e) => setNext(e.target.value)}
        />
        <input
          type="password"
          required
          minLength={12}
          autoComplete="new-password"
          placeholder="Confirm new password"
          className={inputClass}
          value={confirm}
          onChange={(e) => setConfirm(e.target.value)}
        />
        {error && (
          <p role="alert" className="text-sm font-semibold text-danger">
            {error}
          </p>
        )}
        {done && <p className="text-sm font-semibold text-success">Password updated.</p>}
        <button
          type="submit"
          disabled={mutation.isPending}
          className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
        >
          {mutation.isPending ? 'Updating…' : 'Update password'}
        </button>
      </form>
    </GlassPanel>
  );
}

function TwoFactorSection() {
  const { user } = useSession();
  const queryClient = useQueryClient();
  const enabled = user?.has_2fa ?? false;
  const [step, setStep] = useState<'idle' | 'setup' | 'enable' | 'disable'>('idle');
  const [secret, setSecret] = useState('');
  const [uri, setUri] = useState('');
  const [code, setCode] = useState('');
  const [password, setPassword] = useState('');
  const [recoveryCodes, setRecoveryCodes] = useState<string[]>([]);
  const [error, setError] = useState('');

  const refreshUser = () => queryClient.invalidateQueries({ queryKey: ['me'] });

  const setup = useMutation({
    mutationFn: twoFactorSetup,
    onSuccess: (data) => {
      setSecret(data.secret);
      setUri(data.provisioning_uri);
      setStep('enable');
    },
    onError: (err) => setError(err instanceof Error ? err.message : 'Setup failed.'),
  });

  const enable = useMutation({
    mutationFn: () => twoFactorEnable(code),
    onSuccess: (data) => {
      setRecoveryCodes(data.recovery_codes);
      setStep('idle');
      setCode('');
      refreshUser();
    },
    onError: (err) => setError(err instanceof Error ? err.message : 'Invalid code.'),
  });

  const disable = useMutation({
    mutationFn: () => twoFactorDisable(password, code),
    onSuccess: () => {
      setStep('idle');
      setCode('');
      setPassword('');
      refreshUser();
    },
    onError: (err) => setError(err instanceof Error ? err.message : 'Failed.'),
  });

  return (
    <GlassPanel>
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold">Two-factor authentication</h2>
        <span
          className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-bold ${
            enabled ? 'bg-success/15 text-success' : 'bg-foreground/10 text-foreground/60'
          }`}
        >
          {enabled ? 'enabled' : 'disabled'}
        </span>
      </div>

      {recoveryCodes.length > 0 && (
        <div className="mt-4 rounded-md border border-warning/40 bg-warning/10 p-3">
          <p className="text-sm font-semibold">
            Save these recovery codes — they are shown only once:
          </p>
          <ul className="mt-2 grid grid-cols-2 gap-1 font-mono text-xs">
            {recoveryCodes.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>
        </div>
      )}

      {step === 'idle' && !enabled && (
        <button
          type="button"
          onClick={() => {
            setError('');
            setup.mutate();
          }}
          disabled={setup.isPending}
          className="mt-4 rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
        >
          {setup.isPending ? 'Preparing…' : 'Enable 2FA'}
        </button>
      )}

      {step === 'enable' && (
        <div className="mt-4 flex flex-col gap-3">
          <p className="text-sm text-foreground/70">
            Add this secret to your authenticator app:
          </p>
          <code className="block break-all rounded-md bg-foreground/90 p-3 font-mono text-sm text-white">
            {secret}
          </code>
          <p className="text-xs text-foreground/50">
            Manual entry URI: {uri}
          </p>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            6-digit code
            <input
              inputMode="numeric"
              pattern="[0-9]{6}"
              maxLength={6}
              className={inputClass}
              value={code}
              onChange={(e) => setCode(e.target.value)}
            />
          </label>
          {error && <p className="text-sm font-semibold text-danger">{error}</p>}
          <button
            type="button"
            onClick={() => {
              setError('');
              enable.mutate();
            }}
            disabled={enable.isPending || code.length !== 6}
            className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
          >
            Verify & enable
          </button>
        </div>
      )}

      {enabled && step === 'idle' && (
        <button
          type="button"
          onClick={() => setStep('disable')}
          className="mt-4 rounded-md border border-danger/40 px-4 py-2 text-sm font-bold text-danger hover:bg-danger/10"
        >
          Disable 2FA
        </button>
      )}

      {step === 'disable' && (
        <div className="mt-4 flex flex-col gap-3">
          <input
            type="password"
            placeholder="Password"
            autoComplete="current-password"
            className={inputClass}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <input
            inputMode="numeric"
            pattern="[0-9]{6}"
            maxLength={6}
            placeholder="Authenticator code"
            className={inputClass}
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
          {error && <p className="text-sm font-semibold text-danger">{error}</p>}
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => {
                setError('');
                disable.mutate();
              }}
              disabled={disable.isPending || !password || code.length !== 6}
              className="rounded-md bg-danger px-4 py-2 text-sm font-bold text-white transition-colors hover:opacity-90 disabled:opacity-60"
            >
              Confirm disable
            </button>
            <button
              type="button"
              onClick={() => {
                setStep('idle');
                setError('');
              }}
              className="rounded-md border border-border/40 px-4 py-2 text-sm font-bold text-foreground/80 hover:bg-primary-soft/60"
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </GlassPanel>
  );
}

export function SecurityPage() {
  return (
    <div className="flex max-w-xl flex-col gap-6">
      <PageHeader title="Security" description="Password and two-factor authentication." />
      <PasswordSection />
      <TwoFactorSection />
    </div>
  );
}
