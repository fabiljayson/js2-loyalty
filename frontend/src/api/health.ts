import { apiFetch } from './client';
import type { HealthResponse } from '../types/api';

export function getHealth() {
  return apiFetch<HealthResponse>('/health/');
}
