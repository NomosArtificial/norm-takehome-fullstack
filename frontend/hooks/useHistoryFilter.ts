/**
 * Custom hook for filtering search history
 */

import { useMemo } from 'react';
import type { SearchHistory } from '@/types';

/**
 * Filter search history based on query and response content
 * @param searches - Array of search history items
 * @param filter - Filter string to match against
 * @returns Filtered array of search history items
 */
export function useHistoryFilter(searches: SearchHistory[], filter: string): SearchHistory[] {
  return useMemo(() => {
    if (!filter) return searches;

    const lowerFilter = filter.toLowerCase();
    return searches.filter(
      (search) =>
        search.query.toLowerCase().includes(lowerFilter) ||
        search.response.response.toLowerCase().includes(lowerFilter)
    );
  }, [searches, filter]);
}