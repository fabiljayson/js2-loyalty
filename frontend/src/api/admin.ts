import { apiFetch } from './client';
import type {
  AdminMerchant,
  AdminPayment,
  AuditLogEntry,
  PlatformStats,
} from '../types/api';

export function getAdminMerchants() {
  return apiFetch<{ results: AdminMerchant[] }>('/api/v1/admin/merchants');
}

export function setMerchantStatus(merchantId: string, status: 'active' | 'suspended') {
  return apiFetch<AdminMerchant>(`/api/v1/admin/merchants/${merchantId}/status`, {
    method: 'POST',
    body: JSON.stringify({ status }),
  });
}

export function getAdminPayments() {
  return apiFetch<{ results: AdminPayment[] }>('/api/v1/admin/payments');
}

export function confirmPayment(paymentId: string) {
  return apiFetch<AdminPayment>(`/api/v1/admin/payments/${paymentId}/confirm`, {
    method: 'POST',
  });
}

export function getAuditLogs(params?: { action?: string; q?: string }) {
  const query = new URLSearchParams();
  if (params?.action) query.set('action', params.action);
  if (params?.q) query.set('q', params.q);
  const suffix = query.size ? `?${query.toString()}` : '';
  return apiFetch<{ results: AuditLogEntry[] }>(`/api/v1/admin/audit-logs${suffix}`);
}

export function getPlatformStats() {
  return apiFetch<{ stats: PlatformStats }>('/api/v1/admin/analytics');
}
