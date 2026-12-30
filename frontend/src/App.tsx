import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import type { ReactNode } from 'react';

import { SessionProvider, useSession } from './auth/session';
import { AppShell } from './components/AppShell';
import { AdminAuditPage } from './features/admin/AdminAuditPage';
import { AdminDashboardPage } from './features/admin/AdminDashboardPage';
import { AdminPaymentsPage } from './features/admin/AdminPaymentsPage';
import { BillingPage } from './features/merchant/BillingPage';
import { LocationsPage } from './features/merchant/LocationsPage';
import { TeamPage } from './features/merchant/TeamPage';
import { MerchantDashboardPage } from './features/merchant/DashboardPage';
import { MerchantProgramsPage } from './features/merchant/ProgramsPage';
import { SettingsPage } from './features/merchant/SettingsPage';
import { CustomerCardsPage } from './features/customer/CardsPage';
import { NotificationsPage } from './features/notifications/NotificationsPage';
import { RewardsPage } from './features/rewards/RewardsPage';
import { AcceptInvitePage } from './features/auth/AcceptInvitePage';
import { LoginPage } from './features/auth/LoginPage';
import { RegisterPage } from './features/auth/RegisterPage';
import { SecurityPage } from './features/account/SecurityPage';
import { LandingPage } from './features/public-site/LandingPage';
import { LegalPage } from './features/legal/LegalPage';
import { StaffScanPage } from './features/staff/ScanPage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: false,
      refetchOnWindowFocus: false,
    },
  },
});

function NotFound() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-surface px-6 text-foreground">
      <div className="glass max-w-md rounded-lg p-6 text-center">
        <h1 className="text-2xl font-bold">Page not found</h1>
        <p className="mt-2 text-foreground/80">The page you requested does not exist.</p>
      </div>
    </main>
  );
}

function RequireAuth({ children }: { children: ReactNode }) {
  const { user, isLoading } = useSession();
  if (isLoading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-surface text-foreground/70">
        Loading…
      </main>
    );
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

function AppIndexRedirect() {
  const { isMerchantAdmin } = useSession();
  return <Navigate to={isMerchantAdmin ? '/app/dashboard' : '/app/cards'} replace />;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <SessionProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/invite/accept" element={<AcceptInvitePage />} />
            <Route path="/legal" element={<LegalPage />} />
            <Route
              path="/app"
              element={
                <RequireAuth>
                  <AppShell />
                </RequireAuth>
              }
            >
              <Route index element={<AppIndexRedirect />} />
              <Route path="dashboard" element={<MerchantDashboardPage />} />
              <Route path="programs" element={<MerchantProgramsPage />} />
              <Route path="billing" element={<BillingPage />} />
              <Route path="locations" element={<LocationsPage />} />
              <Route path="team" element={<TeamPage />} />
              <Route path="settings" element={<SettingsPage />} />
              <Route path="security" element={<SecurityPage />} />
              <Route path="admin" element={<AdminDashboardPage />} />
              <Route path="admin/payments" element={<AdminPaymentsPage />} />
              <Route path="admin/audit" element={<AdminAuditPage />} />
              <Route path="cards" element={<CustomerCardsPage />} />
              <Route path="rewards" element={<RewardsPage />} />
              <Route path="notifications" element={<NotificationsPage />} />
              <Route path="scan" element={<StaffScanPage />} />
            </Route>
            <Route path="*" element={<NotFound />} />
          </Routes>
        </BrowserRouter>
      </SessionProvider>
    </QueryClientProvider>
  );
}
