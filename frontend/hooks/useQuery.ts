/**
 * Custom hook for managing legal query state and API calls
 */

import { useState, useCallback } from 'react';
import { queryLaws } from '@/services/api';
import { QueryState, QueryResponse } from '@/types';

/**
 * Hook for managing query operations
 * @returns Query state and handler function
 */
export function useQuery() {
  const [state, setState] = useState<QueryState>({
    isLoading: false,
    data: null,
    error: null,
  });

  /**
   * Handles submitting a query to the backend API
   * @param query - The legal question to search for
   */
  const handleQuery = useCallback(async (query: string) => {
    // Reset state and start loading
    setState({
      isLoading: true,
      data: null,
      error: null,
    });

    try {
      // Call API and update state with response
      const response = await queryLaws(query);
      setState({
        isLoading: false,
        data: response,
        error: null,
      });
    } catch (err) {
      // Handle errors gracefully
      const errorMessage = err instanceof Error
        ? err.message
        : 'An error occurred while processing your query';

      setState({
        isLoading: false,
        data: null,
        error: errorMessage,
      });
    }
  }, []);

  return {
    ...state,
    handleQuery,
  };
}