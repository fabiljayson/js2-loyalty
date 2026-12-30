import { apiFetch } from './client';
import type {
  Invoice,
  PaymentTransaction,
  Subscription,
  SubscriptionPlan,
} from '../types/api';

export function getPlans() {
  return apiFetch<{ results: SubscriptionPlan[] }>('/api/v1/public/plans');
}

export function getMySubscription() {
  return apiFetch<{ subscription: Subscription | null }>(
    '/api/v1/merchants/me/subscription',
  );
}

export function subscribeToPlan(planId: string) {
  return apiFetch<{
    subscription: Subscription;
    payment: PaymentTransaction;
  }>('/api/v1/merchants/me/subscription', {
    method: 'POST',
    body: JSON.stringify({ plan_id: planId }),
  });
}

export function getMyInvoices() {
  return apiFetch<{ results: Invoice[] }>('/api/v1/merchants/me/invoices');
}
