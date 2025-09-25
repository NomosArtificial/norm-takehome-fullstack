/**
 * Redux slice for managing search history state
 */

import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { QueryResponse } from '@/types';

/**
 * Represents a single search history entry
 */
export interface HistoryEntry {
  id: string;
  timestamp: string;
  query: string;
  response: QueryResponse;
}

/**
 * State shape for search history
 */
export interface HistoryState {
  searches: HistoryEntry[];
  currentSearch: QueryResponse | null;
  maxHistorySize: number;
}

const initialState: HistoryState = {
  searches: [],
  currentSearch: null,
  maxHistorySize: 50,
};

/**
 * Helper function to load history from localStorage
 */
const loadHistoryFromStorage = (): HistoryEntry[] => {
  if (typeof window === 'undefined') return [];

  try {
    const stored = localStorage.getItem('searchHistory');
    if (stored) {
      const parsed = JSON.parse(stored);
      return Array.isArray(parsed) ? parsed : [];
    }
  } catch (error) {
    console.error('Failed to load history from localStorage:', error);
  }
  return [];
};

/**
 * Helper function to save history to localStorage
 */
const saveHistoryToStorage = (searches: HistoryEntry[]) => {
  if (typeof window === 'undefined') return;

  try {
    localStorage.setItem('searchHistory', JSON.stringify(searches));
  } catch (error) {
    console.error('Failed to save history to localStorage:', error);
  }
};

const historySlice = createSlice({
  name: 'history',
  initialState,
  reducers: {
    /**
     * Add a new search to history
     */
    addSearchToHistory: (state, action: PayloadAction<QueryResponse>) => {
      const newEntry: HistoryEntry = {
        id: `search_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        timestamp: new Date().toISOString(),
        query: action.payload.query,
        response: action.payload,
      };

      // Add to beginning of array (most recent first)
      state.searches.unshift(newEntry);

      // Limit history size
      if (state.searches.length > state.maxHistorySize) {
        state.searches = state.searches.slice(0, state.maxHistorySize);
      }

      // Update current search
      state.currentSearch = action.payload;

      // Persist to localStorage
      saveHistoryToStorage(state.searches);
    },

    /**
     * Load a search from history as the current search
     */
    loadSearchFromHistory: (state, action: PayloadAction<string>) => {
      const entry = state.searches.find(s => s.id === action.payload);
      if (entry) {
        state.currentSearch = entry.response;
      }
    },

    /**
     * Set the current search without adding to history
     */
    setCurrentSearch: (state, action: PayloadAction<QueryResponse | null>) => {
      state.currentSearch = action.payload;
    },

    /**
     * Clear all search history
     */
    clearHistory: (state) => {
      state.searches = [];
      state.currentSearch = null;
      saveHistoryToStorage([]);
    },

    /**
     * Remove a specific search from history
     */
    removeFromHistory: (state, action: PayloadAction<string>) => {
      state.searches = state.searches.filter(s => s.id !== action.payload);
      saveHistoryToStorage(state.searches);
    },

    /**
     * Initialize history from localStorage
     */
    initializeHistory: (state) => {
      state.searches = loadHistoryFromStorage();
    },
  },
});

export const {
  addSearchToHistory,
  loadSearchFromHistory,
  setCurrentSearch,
  clearHistory,
  removeFromHistory,
  initializeHistory,
} = historySlice.actions;

export default historySlice.reducer;