import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  getNotifications,
  markAllNotificationsRead,
  markNotificationRead,
} from '../../api/notifications';
import { PageHeader } from '../../components/AppShell';
import { GlassPanel } from '../../components/ui/GlassPanel';
import type { AppNotification } from '../../types/api';

function NotificationItem({ notification }: { notification: AppNotification }) {
  const queryClient = useQueryClient();
  const markRead = useMutation({
    mutationFn: () => markNotificationRead(notification.id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['notifications'] }),
  });

  const unread = notification.read_at === null;
  return (
    <GlassPanel className={unread ? 'border-primary/50' : ''}>
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold">{notification.title}</h2>
            {unread && (
              <span className="inline-flex rounded-full bg-primary px-2 py-0.5 text-xs font-bold text-white">
                New
              </span>
            )}
          </div>
          {notification.body && (
            <p className="mt-1 text-sm text-foreground/70">{notification.body}</p>
          )}
          <p className="mt-1 text-xs font-semibold text-foreground/50">
            {new Date(notification.created_at).toLocaleString()}
          </p>
        </div>
        {unread && (
          <button
            type="button"
            onClick={() => markRead.mutate()}
            disabled={markRead.isPending}
            className="shrink-0 rounded-md border border-border/40 px-3 py-1.5 text-xs font-bold text-foreground/80 hover:bg-primary-soft/60"
          >
            Mark read
          </button>
        )}
      </div>
    </GlassPanel>
  );
}

export function NotificationsPage() {
  const queryClient = useQueryClient();
  const notifications = useQuery({ queryKey: ['notifications'], queryFn: () => getNotifications() });
  const markAll = useMutation({
    mutationFn: markAllNotificationsRead,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['notifications'] }),
  });

  const unreadCount =
    notifications.data?.results.filter((n) => n.read_at === null).length ?? 0;

  return (
    <div>
      <PageHeader title="Notifications" description="Rewards, payments, and account updates." />
      <div className="mb-4 flex justify-end">
        <button
          type="button"
          onClick={() => markAll.mutate()}
          disabled={markAll.isPending || unreadCount === 0}
          className="rounded-md border border-border/40 px-4 py-2 text-sm font-bold text-foreground/80 transition-colors hover:bg-primary-soft/60 disabled:opacity-60"
        >
          Mark all read
        </button>
      </div>
      <div className="flex flex-col gap-3">
        {notifications.isPending && <p className="text-foreground/70">Loading…</p>}
        {notifications.data?.results.length === 0 && (
          <GlassPanel>
            <p className="text-foreground/70">No notifications yet.</p>
          </GlassPanel>
        )}
        {notifications.data?.results.map((n) => (
          <NotificationItem key={n.id} notification={n} />
        ))}
      </div>
    </div>
  );
}
