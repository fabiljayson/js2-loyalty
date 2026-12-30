import { NavLink, Outlet, useNavigate } from 'react-router-dom';

import { GlassPanel } from './ui/GlassPanel';
import { useSession } from '../auth/session';
import { cn } from '../lib/utils';

const linkClass = ({ isActive }: { isActive: boolean }) =>
  cn(
    'rounded-md px-3 py-2 text-sm font-semibold transition-colors duration-150',
    isActive
      ? 'bg-primary-soft text-primary-strong'
      : 'text-foreground/80 hover:bg-primary-soft/60 hover:text-foreground',
  );

export function AppShell() {
  const { user, merchant, isMerchantAdmin, signOut } = useSession();
  const navigate = useNavigate();

  const handleSignOut = async () => {
    await signOut();
    navigate('/');
  };

  return (
    <div className="min-h-screen bg-surface text-foreground">
      <header className="glass sticky top-0 z-10 border-x-0 border-t-0">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-6 py-3">
          <NavLink to="/app" className="text-lg font-bold text-primary-strong">
            JS2 Loyalty
          </NavLink>
          <nav aria-label="Main" className="flex flex-wrap items-center gap-1">
            {isMerchantAdmin && (
              <>
                <NavLink to="/app/dashboard" className={linkClass}>
                  Dashboard
                </NavLink>
                <NavLink to="/app/programs" className={linkClass}>
                  Programs
                </NavLink>
                <NavLink to="/app/billing" className={linkClass}>
                  Billing
                </NavLink>
                <NavLink to="/app/locations" className={linkClass}>
                  Locations
                </NavLink>
                <NavLink to="/app/team" className={linkClass}>
                  Team
                </NavLink>
                <NavLink to="/app/settings" className={linkClass}>
                  Settings
                </NavLink>
              </>
            )}
            {user?.is_superuser && (
              <>
                <NavLink to="/app/admin" className={linkClass}>
                  Admin
                </NavLink>
                <NavLink to="/app/admin/payments" className={linkClass}>
                  Payments
                </NavLink>
                <NavLink to="/app/admin/audit" className={linkClass}>
                  Audit
                </NavLink>
              </>
            )}
            <NavLink to="/app/cards" className={linkClass}>
              My Cards
            </NavLink>
            <NavLink to="/app/rewards" className={linkClass}>
              Rewards
            </NavLink>
            <NavLink to="/app/notifications" className={linkClass}>
              Alerts
            </NavLink>
            <NavLink to="/app/scan" className={linkClass}>
              Scan
            </NavLink>
            <NavLink to="/legal" className={linkClass}>
              Legal
            </NavLink>
            <NavLink to="/app/security" className={linkClass}>
              Security
            </NavLink>
          </nav>
          <div className="flex items-center gap-3 text-sm">
            <span className="font-semibold">
              {merchant?.display_name ?? user?.email}
            </span>
            <button
              type="button"
              onClick={handleSignOut}
              className="rounded-md border border-border/40 px-3 py-1.5 text-sm font-semibold text-foreground/80 transition-colors hover:bg-primary-soft/60"
            >
              Sign out
            </button>
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-6 py-8">
        <Outlet />
      </main>
    </div>
  );
}

export function PageHeader({ title, description }: { title: string; description?: string }) {
  return (
    <div className="mb-6">
      <h1 className="text-2xl font-bold">{title}</h1>
      {description && <p className="mt-1 text-foreground/70">{description}</p>}
    </div>
  );
}

export function StatCard({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <GlassPanel className="p-4">
      <p className="text-sm font-semibold text-foreground/70">{label}</p>
      <p className="mt-1 text-2xl font-bold text-primary-strong">{value}</p>
    </GlassPanel>
  );
}
