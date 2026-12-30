import { apiFetch } from './client';
import type { AppNotification } from '../types/api';

export function getNotifications(unreadOnly = false) {
  return apiFetch<{ results: AppNotification[] }>(
    `/api/v1/notifications${unreadOnly ? '?unread=1' : ''}`,
  );
}

export function markNotificationRead(id: string) {
  return apiFetch<AppNotification>(`/api/v1/notifications/${id}/read`, {
    method: 'POST',
  });
}

export function markAllNotificationsRead() {
  return apiFetch<{ marked_read: number }>('/api/v1/notifications/read-all', {
    method: 'POST',
  });
}
