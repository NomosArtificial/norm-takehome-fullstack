/**
 * Query input component for searching legal documents
 * Provides a search field with example queries and loading states
 */

'use client';

import { useState } from 'react';
import { Box, TextField, Stack, InputAdornment } from '@mui/material';
import { COLORS } from '@/constants/theme';
import { PLACEHOLDER_TEXT } from '@/constants/queries';
import SearchButton from '@/components/query/SearchButton';
import ExampleChips from '@/components/query/ExampleChips';

interface QueryInputProps {
  /** Callback when query is submitted */
  onSubmit: (query: string) => void;
  /** Whether a query is currently being processed */
  isLoading: boolean;
}

/**
 * Main query input component with search field and example queries
 * @param onSubmit - Handler for query submission
 * @param isLoading - Loading state indicator
 */
export default function QueryInput({ onSubmit, isLoading }: QueryInputProps) {
  const [query, setQuery] = useState('');

  /**
   * Handles form submission
   * Validates query is not empty before submitting
   */
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onSubmit(query.trim());
    }
  };

  /**
   * Handles clicking on an example query chip
   * Sets the query and immediately submits it
   */
  const handleExampleClick = (example: string) => {
    setQuery(example);
    onSubmit(example);
  };

  return (
    <Box sx={{ width: '100%', maxWidth: '56rem', mx: 'auto' }}>
      <form onSubmit={handleSubmit}>
        <Stack spacing={2}>
          {/* Main search input field */}
          <TextField
            fullWidth
            placeholder={PLACEHOLDER_TEXT}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => {
              // Submit on Enter key press
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit(e as any);
              }
            }}
            disabled={isLoading}
            variant="outlined"
            size="medium"
            sx={{
              backgroundColor: COLORS.backgroundPaper,
              '& .MuiOutlinedInput-root': {
                '&:hover fieldset': {
                  borderColor: COLORS.primary,
                },
                '&.Mui-focused fieldset': {
                  borderColor: COLORS.primary,
                },
              },
            }}
            InputProps={{
              endAdornment: (
                <InputAdornment position="end">
                  <SearchButton
                    isLoading={isLoading}
                    disabled={isLoading || !query.trim()}
                  />
                </InputAdornment>
              ),
            }}
          />

          {/* Example query chips */}
          <ExampleChips
            onExampleClick={handleExampleClick}
            disabled={isLoading}
          />
        </Stack>
      </form>
    </Box>
  );
}