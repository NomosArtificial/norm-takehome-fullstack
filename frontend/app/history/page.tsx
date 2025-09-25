/**
 * History page component for viewing and managing search history
 */

'use client';

import { Container, Box, ThemeProvider, createTheme, Grid } from '@mui/material';
import HeaderNav from '@/components/HeaderNav';
import SearchHistoryCard from '@/components/history/SearchHistoryCard';
import EmptyHistoryState from '@/components/history/EmptyHistoryState';
import HistoryHeader from '@/components/history/HistoryHeader';
import HistorySearchBar from '@/components/history/HistorySearchBar';
import ConfirmationAlert from '@/components/common/ConfirmationAlert';
import { COLORS, TYPOGRAPHY, SPACING } from '@/constants/theme';
import { useAppDispatch, useAppSelector } from '@/store/hooks';
import { useHistoryFilter } from '@/hooks/useHistoryFilter';
import {
  loadSearchFromHistory,
  removeFromHistory,
  clearHistory,
} from '@/store/slices/historySlice';
import { useState } from 'react';
import { useRouter } from 'next/navigation';

/**
 * MUI theme configuration using centralized constants
 */
const theme = createTheme({
  palette: {
    primary: {
      main: COLORS.primary,
    },
    secondary: {
      main: COLORS.textSecondary,
    },
  },
  typography: {
    fontFamily: TYPOGRAPHY.fontFamily,
  },
});

/**
 * History page displaying all past searches
 */
export default function HistoryPage() {
  const dispatch = useAppDispatch();
  const router = useRouter();
  const searches = useAppSelector((state) => state.history.searches);
  const [searchFilter, setSearchFilter] = useState('');
  const [showClearConfirm, setShowClearConfirm] = useState(false);

  const filteredSearches = useHistoryFilter(searches, searchFilter);
  const handleLoadSearch = (id: string) => {
    dispatch(loadSearchFromHistory(id));
    router.push('/');
  };

  const handleRemoveSearch = (id: string) => {
    dispatch(removeFromHistory(id));
  };

  const handleClearHistory = () => {
    dispatch(clearHistory());
    setShowClearConfirm(false);
  };

  return (
    <ThemeProvider theme={theme}>
      <Box sx={{ minHeight: '100vh', backgroundColor: COLORS.backgroundMain }}>
        <HeaderNav signOut={() => {}} />

        <Container maxWidth="lg" sx={{ py: SPACING.xxl }}>
          <HistoryHeader />
          <HistorySearchBar
            searchFilter={searchFilter}
            onSearchChange={setSearchFilter}
            hasItems={searches.length > 0}
            onClearAll={() => setShowClearConfirm(true)}
          />

          {showClearConfirm && (
            <ConfirmationAlert
              message="Are you sure you want to clear all search history? This cannot be undone."
              confirmText="Clear All"
              onConfirm={handleClearHistory}
              onCancel={() => setShowClearConfirm(false)}
            />
          )}

          {filteredSearches.length === 0 ? (
            <EmptyHistoryState hasFilter={!!searchFilter} />
          ) : (
            <Grid container spacing={2}>
              {filteredSearches.map((search) => (
                <Grid size={12} key={search.id}>
                  <SearchHistoryCard
                    search={search}
                    onLoad={handleLoadSearch}
                    onRemove={handleRemoveSearch}
                  />
                </Grid>
              ))}
            </Grid>
          )}
        </Container>
      </Box>
    </ThemeProvider>
  );
}