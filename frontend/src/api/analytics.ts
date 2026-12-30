import { apiFetch } from './client';
import type { DashboardStats } from '../types/api';

export function getMerchantDashboard() {
  return apiFetch<{ stats: DashboardStats }>('/api/v1/merchants/me/dashboard');
}
