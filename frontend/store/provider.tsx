/**
 * Redux Provider component for Next.js App Router
 */

'use client';

import { Provider } from 'react-redux';
import { store } from './index';
import { useEffect } from 'react';
import { initializeHistory } from './slices/historySlice';

export function ReduxProvider({ children }: { children: React.ReactNode }) {
  useEffect(() => {
    // Initialize history from localStorage on mount
    store.dispatch(initializeHistory());
  }, []);

  return <Provider store={store}>{children}</Provider>;
}