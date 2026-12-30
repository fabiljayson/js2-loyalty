import { apiFetch } from './client';
import type { User } from '../types/api';

export function changePassword(currentPassword: string, newPassword: string) {
  return apiFetch<User>('/api/v1/auth/password/change', {
    method: 'POST',
    body: JSON.stringify({
      current_password: currentPassword,
      new_password: newPassword,
    }),
  });
}

export function twoFactorSetup() {
  return apiFetch<{ secret: string; provisioning_uri: string }>('/api/v1/auth/2fa/setup', {
    method: 'POST',
  });
}

export function twoFactorEnable(code: string) {
  return apiFetch<{ recovery_codes: string[] }>('/api/v1/auth/2fa/enable', {
    method: 'POST',
    body: JSON.stringify({ code }),
  });
}

export function twoFactorDisable(password: string, code: string) {
  return apiFetch<void>('/api/v1/auth/2fa/disable', {
    method: 'POST',
    body: JSON.stringify({ password, code }),
  });
}

export function acceptInvite(
  token: string,
  input: { password?: string; first_name?: string; last_name?: string },
) {
  return apiFetch<{ user: User }>('/api/v1/invitations/accept', {
    method: 'POST',
    body: JSON.stringify({ token, ...input }),
  });
}
