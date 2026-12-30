import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import type { ReactElement, ReactNode } from 'react';

import { AcceptInvitePage } from './features/auth/AcceptInvitePage';
import { LoginPage } from './features/auth/LoginPage';
import { RegisterPage } from './features/auth/RegisterPage';

function wrapper(
  initialEntries: string[] = ['/'],
): ({ children }: { children: ReactNode }) => ReactElement {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return ({ children }) => (
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={initialEntries}>{children}</MemoryRouter>
    </QueryClientProvider>
  );
}

describe('auth pages', () => {
  it('renders the login form', () => {
    render(<LoginPage />, { wrapper: wrapper(['/login']) });
    expect(screen.getByRole('heading', { name: 'Sign in' })).toBeInTheDocument();
    expect(screen.getByLabelText('Email')).toBeInTheDocument();
    expect(screen.getByLabelText('Password')).toBeInTheDocument();
  });

  it('renders both register modes', () => {
    render(<RegisterPage />, { wrapper: wrapper(['/register']) });
    expect(screen.getByRole('heading', { name: 'Create account' })).toBeInTheDocument();
    expect(screen.getByRole('tab', { name: 'Customer' })).toBeInTheDocument();
    expect(screen.getByRole('tab', { name: 'Merchant' })).toBeInTheDocument();
  });

  it('renders invite acceptance with token', () => {
    render(<AcceptInvitePage />, {
      wrapper: wrapper(['/invite/accept?token=abc123']),
    });
    expect(screen.getByRole('heading', { name: 'Accept invitation' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Accept invite' })).toBeEnabled();
  });

  it('shows error when invite token is missing', () => {
    render(<AcceptInvitePage />, { wrapper: wrapper(['/invite/accept']) });
    expect(screen.getByRole('alert')).toHaveTextContent('Missing invite token');
    expect(screen.getByRole('button', { name: 'Accept invite' })).toBeDisabled();
  });
});
