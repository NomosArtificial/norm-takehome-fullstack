/**
 * Main page component for the Westeros Legal Archives application
 * Integrates all query, response, and citation components
 */

'use client';

import { Container, Box, Typography, ThemeProvider, createTheme, Collapse } from '@mui/material';
import HeaderNav from '@/components/HeaderNav';
import QueryInput from '@/components/query/QueryInput';
import ResponseDisplay from '@/components/response/ResponseDisplay';
import CitationsList from '@/components/citations/CitationsList';
import { useQueryWithRedux } from '@/hooks/useQueryWithRedux';
import { COLORS, TYPOGRAPHY, SPACING } from '@/constants/theme';
import { useState } from 'react';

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
 * Main application page
 * Provides the legal document search interface with AI-powered responses
 */
export default function Page() {
  const { data, handleQuery: reduxHandleQuery, history } = useQueryWithRedux();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [headerExpanded, setHeaderExpanded] = useState(history.length === 0);
  const handleQuery = async (query: string) => {
    setIsLoading(true);
    setError(null);
    setHeaderExpanded(false);

    try {
      await reduxHandleQuery(query);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An error occurred';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <Box sx={{ minHeight: '100vh', backgroundColor: COLORS.backgroundMain }}>
        <HeaderNav signOut={() => {}} />

        <Container maxWidth="lg" sx={{ py: SPACING.xxl }}>
          <Collapse in={headerExpanded} timeout={600}>
            <Box sx={{ textAlign: 'center', mb: SPACING.xxl }}>
              <Typography
                variant="h3"
                component="h1"
                color={COLORS.textPrimary}
                fontWeight="bold"
                sx={{ mb: SPACING.md }}
              >
                Westeros Legal Archives
              </Typography>
              <Typography variant="h6" color={COLORS.textSecondary}>
                Search through the laws of the Seven Kingdoms using AI-powered legal analysis
              </Typography>
            </Box>
          </Collapse>

          <QueryInput onSubmit={handleQuery} isLoading={isLoading} />
          <ResponseDisplay data={data} isLoading={isLoading} error={error} />
          {data && <CitationsList citations={data.citations} isLoading={isLoading} />}
        </Container>
      </Box>
    </ThemeProvider>
  );
}
