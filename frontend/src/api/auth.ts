import { apiFetch } from './client';
import type { Merchant, User } from '../types/api';

export function login(email: string, password: string) {
  return apiFetch<User>('/api/v1/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
}

export function logout() {
  return apiFetch<void>('/api/v1/auth/logout', { method: 'POST' });
}

export function registerCustomer(input: {
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
  phone?: string;
}) {
  return apiFetch<User>('/api/v1/auth/register/customer', {
    method: 'POST',
    body: JSON.stringify(input),
  });
}

export function registerMerchant(input: {
  business_name: string;
  slug: string;
  owner_email: string;
  owner_password: string;
  owner_first_name?: string;
  owner_last_name?: string;
  phone?: string;
  country?: string;
}) {
  return apiFetch<User>('/api/v1/auth/register/merchant', {
    method: 'POST',
    body: JSON.stringify(input),
  });
}

export function fetchMe() {
  return apiFetch<User>('/api/v1/auth/me');
}

export function fetchMyMerchant() {
  return apiFetch<Merchant>('/api/v1/merchants/me');
}
