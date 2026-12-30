import { apiFetch } from './client';
import type {
  CustomerProgram,
  LoyaltyCard,
  MerchantProgram,
  QRTokenResponse,
  StampResult,
} from '../types/api';

export function getCustomerPrograms() {
  return apiFetch<{ results: CustomerProgram[] }>('/api/v1/customers/me/programs');
}

export function getMyCards() {
  return apiFetch<{ results: LoyaltyCard[] }>('/api/v1/customers/me/cards');
}

export function enrollInProgram(programId: string) {
  return apiFetch<LoyaltyCard>('/api/v1/customers/me/cards', {
    method: 'POST',
    body: JSON.stringify({ program_id: programId }),
  });
}

export function getMerchantPrograms() {
  return apiFetch<{ results: MerchantProgram[] }>('/api/v1/merchants/me/programs');
}

export function issueCardToken(cardId: string) {
  return apiFetch<QRTokenResponse>(`/api/v1/customers/me/cards/${cardId}/qr-token`, {
    method: 'POST',
  });
}

export function staffStamp(qrToken: string, purchaseAmount?: number) {
  return apiFetch<StampResult>('/api/v1/staff/stamps', {
    method: 'POST',
    body: JSON.stringify({
      qr_token: qrToken,
      ...(purchaseAmount !== undefined ? { purchase_amount: purchaseAmount } : {}),
    }),
  });
}
