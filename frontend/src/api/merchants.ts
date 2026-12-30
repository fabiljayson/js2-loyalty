import { apiFetch } from './client';
import type { MerchantLocation, StaffMember, StaffProfile } from '../types/api';

export function getLocations() {
  return apiFetch<{ results: MerchantLocation[] }>('/api/v1/merchants/me/locations');
}

export function createLocation(input: {
  name: string;
  slug: string;
  address?: string;
  city?: string;
  country?: string;
  phone?: string;
  is_primary?: boolean;
}) {
  return apiFetch<MerchantLocation>('/api/v1/merchants/me/locations', {
    method: 'POST',
    body: JSON.stringify(input),
  });
}

export function updateLocation(id: string, input: Partial<MerchantLocation>) {
  return apiFetch<MerchantLocation>(`/api/v1/merchants/me/locations/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(input),
  });
}

export function deleteLocation(id: string) {
  return apiFetch<void>(`/api/v1/merchants/me/locations/${id}`, { method: 'DELETE' });
}

export function getStaff() {
  return apiFetch<{ results: StaffMember[] }>('/api/v1/merchants/me/staff');
}

export function inviteStaff(email: string, role: 'staff' | 'admin') {
  return apiFetch<{
    id: string;
    email: string;
    role: string;
    status: string;
    invite_token: string;
    expires_in_seconds: number;
  }>('/api/v1/merchants/me/staff/invitations', {
    method: 'POST',
    body: JSON.stringify({ email, role }),
  });
}

export function updateStaffProfile(
  membershipId: string,
  input: Partial<{
    can_scan: boolean;
    can_redeem: boolean;
    can_view_transactions: boolean;
    has_all_locations: boolean;
    is_active: boolean;
    location_ids: string[];
  }>,
) {
  return apiFetch<StaffProfile>(`/api/v1/merchants/me/staff/${membershipId}/profile`, {
    method: 'POST',
    body: JSON.stringify(input),
  });
}
