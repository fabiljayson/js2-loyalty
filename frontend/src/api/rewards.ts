import { apiFetch } from './client';
import type { RedemptionResult, Reward, RewardDefinition } from '../types/api';

export function getMerchantRewardDefinitions() {
  return apiFetch<{ results: RewardDefinition[] }>('/api/v1/merchants/me/rewards');
}

export function createRewardDefinition(input: {
  program_id: string;
  name: string;
  description?: string;
  reward_type?: string;
  value?: number | null;
  max_redemptions?: number | null;
  validity_days?: number | null;
  is_active?: boolean;
}) {
  return apiFetch<RewardDefinition>('/api/v1/merchants/me/rewards', {
    method: 'POST',
    body: JSON.stringify(input),
  });
}

export function getMyRewards() {
  return apiFetch<{ results: Reward[] }>('/api/v1/customers/me/rewards');
}

export function staffRedeem(qrToken: string, rewardId?: string) {
  return apiFetch<RedemptionResult>('/api/v1/staff/redemptions', {
    method: 'POST',
    body: JSON.stringify({
      qr_token: qrToken,
      ...(rewardId ? { reward_id: rewardId } : {}),
    }),
  });
}
