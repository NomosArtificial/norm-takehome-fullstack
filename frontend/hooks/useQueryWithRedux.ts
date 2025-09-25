/**
 * Custom hook for managing legal query state with Redux integration
 */

import { useCallback } from 'react';
import { queryLaws } from '@/services/api';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import { addSearchToHistory, setCurrentSearch, loadSearchFromHistory } from '@/store/slices/historySlice';

/**
 * Hook for managing query operations with Redux
 * @returns Query state and handler function
 */
export function useQueryWithRedux() {
  const dispatch = useAppDispatch();
  const currentSearch = useAppSelector((state) => state.history.currentSearch);
  const searchHistory = useAppSelector((state) => state.history.searches);

  const isLoading = false;
  const data = currentSearch;
  const error = null;

  /**
   * Handles submitting a query to the backend API and saving to Redux
   * @param query - The legal question to search for
   */
  const handleQuery = useCallback(async (query: string) => {
    dispatch(setCurrentSearch(null));
    const existingSearch = searchHistory.find(
      (search) => search.query.toLowerCase().trim() === query.toLowerCase().trim()
    );

    if (existingSearch) {
      dispatch(loadSearchFromHistory(existingSearch.id));
      return existingSearch.response;
    }

    try {
      const response = await queryLaws(query);
      dispatch(addSearchToHistory(response));

      return response;
    } catch (err) {
      const errorMessage = err instanceof Error
        ? err.message
        : 'An error occurred while processing your query';

      throw new Error(errorMessage);
    }
  }, [dispatch, searchHistory]);

  return {
    isLoading,
    data,
    error,
    handleQuery,
    history: searchHistory,
  };
}