import { BrowserQRCodeReader } from '@zxing/browser';
import { useMutation } from '@tanstack/react-query';
import { useEffect, useRef, useState } from 'react';

import { staffStamp } from '../../api/loyalty';
import { staffRedeem } from '../../api/rewards';
import { ApiError } from '../../api/client';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import type { RedemptionResult, StampResult } from '../../types/api';

type ScanMode = 'stamp' | 'redeem';

type ScanState =
  | { kind: 'idle' }
  | { kind: 'scanning' }
  | { kind: 'error'; message: string }
  | { kind: 'stamp'; result: StampResult }
  | { kind: 'redeem'; rewardName: string };

export function StaffScanPage() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [state, setState] = useState<ScanState>({ kind: 'idle' });
  const [mode, setMode] = useState<ScanMode>('stamp');
  const [purchaseAmount, setPurchaseAmount] = useState('');
  const controlsRef = useRef<{ stop: () => void } | null>(null);

  const stamp = useMutation({
    mutationFn: ({
      token,
      amount,
    }: {
      token: string;
      amount?: number;
    }): Promise<StampResult | RedemptionResult> =>
      mode === 'stamp' ? staffStamp(token, amount) : staffRedeem(token),
    onSuccess: (result) => {
      setState(
        mode === 'stamp'
          ? { kind: 'stamp', result: result as StampResult }
          : { kind: 'redeem', rewardName: (result as RedemptionResult).reward_name },
      );
      controlsRef.current?.stop();
      controlsRef.current = null;
    },
    onError: (error) => {
      setState({
        kind: 'error',
        message:
          error instanceof ApiError
            ? error.message
            : 'Stamp failed. Please try again.',
      });
      setTimeout(() => setState({ kind: 'idle' }), 3000);
    },
  });

  useEffect(() => {
    return () => controlsRef.current?.stop();
  }, []);

  const startScanning = async () => {
    setState({ kind: 'scanning' });
    try {
      const reader = new BrowserQRCodeReader();
      const controls = await reader.decodeFromVideoDevice(
        undefined,
        videoRef.current ?? undefined,
        (result) => {
          if (!result) return;
          controls.stop();
          const amount = purchaseAmount ? Number(purchaseAmount) : undefined;
          stamp.mutate({
            token: result.getText(),
            amount:
              mode === 'stamp' && amount !== undefined && !Number.isNaN(amount)
                ? amount
                : undefined,
          });
        },
      );
      controlsRef.current = controls;
    } catch {
      setState({ kind: 'error', message: 'Camera unavailable. Check permissions.' });
    }
  };

  const stopScanning = () => {
    controlsRef.current?.stop();
    controlsRef.current = null;
    if (state.kind === 'scanning') setState({ kind: 'idle' });
  };

  return (
    <div>
      <PageHeader
        title="Scan"
        description="Scan a customer's loyalty QR code to stamp or redeem."
      />
      <div className="mb-4 flex gap-2" role="tablist" aria-label="Scan mode">
        {(['stamp', 'redeem'] as const).map((m) => (
          <button
            key={m}
            type="button"
            role="tab"
            aria-selected={mode === m}
            onClick={() => {
              setMode(m);
              setState({ kind: 'idle' });
            }}
            className={`rounded-md px-3 py-1.5 text-sm font-bold transition-colors ${
              mode === m ? 'bg-primary text-white' : 'bg-primary-soft/60 text-foreground/80'
            }`}
          >
            {m === 'stamp' ? 'Add stamp' : 'Redeem reward'}
          </button>
        ))}
      </div>
      <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
        <GlassPanel>
          <div className="relative mx-auto aspect-square w-full max-w-md overflow-hidden rounded-lg bg-foreground/90">
            <video ref={videoRef} className="h-full w-full object-cover" muted playsInline />
            {state.kind !== 'scanning' && (
              <div className="absolute inset-0 flex items-center justify-center bg-foreground/60">
                <p className="text-sm font-semibold text-white">
                  {state.kind === 'stamp' || state.kind === 'redeem' ? 'Scan complete' : 'Camera off'}
                </p>
              </div>
            )}
          </div>
          <div className="mt-4 flex flex-wrap justify-center gap-3">
            {state.kind === 'scanning' ? (
              <button
                type="button"
                onClick={stopScanning}
                className="rounded-md border border-border/40 px-4 py-2 text-sm font-bold text-foreground/80 hover:bg-primary-soft/60"
              >
                Stop camera
              </button>
            ) : (
              <button
                type="button"
                onClick={startScanning}
                disabled={stamp.isPending}
                className="rounded-md bg-primary px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-primary-strong disabled:opacity-60"
              >
                {state.kind === 'stamp' || state.kind === 'redeem'
                  ? 'Scan another'
                  : 'Start camera'}
              </button>
            )}
          </div>
        </GlassPanel>

        <div className="flex flex-col gap-4">
          {mode === 'stamp' && (
            <GlassPanel>
              <h2 className="text-base font-bold">Purchase amount (optional)</h2>
              <p className="mt-1 text-xs text-foreground/60">
                Required for purchase-based stamp rules.
              </p>
              <input
                type="number"
                min="0"
                step="0.01"
                inputMode="decimal"
                className="mt-3 w-full rounded-md border border-border/40 bg-white/70 px-3 py-2 text-sm font-semibold"
                placeholder="e.g. 5000"
                value={purchaseAmount}
                onChange={(e) => setPurchaseAmount(e.target.value)}
              />
            </GlassPanel>
          )}

          {state.kind === 'stamp' && (
            <GlassPanel aria-live="polite">
              <h2 className="text-base font-bold text-success">Stamp added</h2>
              <p className="mt-2 text-sm text-foreground/80">
                {state.result.stamps_count} / {state.result.stamp_target} stamps
              </p>
              {state.result.completed && (
                <p className="mt-1 text-sm font-bold text-success">
                  Card completed — reward unlocked!
                </p>
              )}
            </GlassPanel>
          )}
          {state.kind === 'redeem' && (
            <GlassPanel aria-live="polite">
              <h2 className="text-base font-bold text-success">Reward redeemed</h2>
              <p className="mt-2 text-sm text-foreground/80">{state.rewardName}</p>
            </GlassPanel>
          )}
          {state.kind === 'error' && (
            <GlassPanel aria-live="assertive">
              <p className="text-sm font-semibold text-danger">{state.message}</p>
            </GlassPanel>
          )}
          {stamp.isPending && (
            <GlassPanel>
              <p className="text-sm font-semibold text-foreground/70">Recording stamp…</p>
            </GlassPanel>
          )}
        </div>
      </div>
    </div>
  );
}
