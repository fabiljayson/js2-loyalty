import { useQuery, useQueryClient } from '@tanstack/react-query';
import { createContext, useCallback, useContext, type ReactNode } from 'react';

import { ApiError } from '../api/client';
import { fetchMe, fetchMyMerchant, logout } from '../api/auth';
import type { Merchant, User } from '../types/api';

type SessionState = {
  user: User | null;
  merchant: Merchant | null;
  isLoading: boolean;
  isMerchantAdmin: boolean;
  signOut: () => Promise<void>;
};

const SessionContext = createContext<SessionState>({
  user: null,
  merchant: null,
  isLoading: true,
  isMerchantAdmin: false,
  signOut: async () => {},
});

export function SessionProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();

  const meQuery = useQuery({
    queryKey: ['me'],
    queryFn: async () => {
      try {
        return await fetchMe();
      } catch (error) {
        if (error instanceof ApiError && (error.status === 401 || error.status === 403)) {
          return null;
        }
        throw error;
      }
    },
    staleTime: 60_000,
  });

  const merchantQuery = useQuery({
    queryKey: ['merchant-me'],
    queryFn: async () => {
      try {
        return await fetchMyMerchant();
      } catch (error) {
        if (error instanceof ApiError && (error.status === 401 || error.status === 403 || error.status === 404)) {
          return null;
        }
        throw error;
      }
    },
    enabled: meQuery.data != null,
    staleTime: 60_000,
  });

  const signOut = useCallback(async () => {
    try {
      await logout();
    } finally {
      queryClient.setQueryData(['me'], null);
      queryClient.setQueryData(['merchant-me'], null);
      await queryClient.invalidateQueries();
    }
  }, [queryClient]);

  const user = meQuery.data ?? null;
  const merchant = merchantQuery.data ?? null;

  return (
    <SessionContext.Provider
      value={{
        user,
        merchant,
        isLoading: meQuery.isPending,
        isMerchantAdmin:
          merchant != null && ['owner', 'admin'].includes(merchant.role ?? ''),
        signOut,
      }}
    >
      {children}
    </SessionContext.Provider>
  );
}

export function useSession() {
  return useContext(SessionContext);
}
