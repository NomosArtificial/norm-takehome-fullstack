/**
 * Component for displaying query responses and loading states
 */

'use client';

import { Typography, Box, Alert } from '@mui/material';
import { QueryResponse } from '@/types';
import { COLORS, TYPOGRAPHY } from '@/constants/theme';
import { SEARCH_LABELS } from '@/constants/queries';
import StyledPaper from '@/components/common/StyledPaper';
import LoadingSkeleton from '@/components/common/LoadingSkeleton';

interface ResponseDisplayProps {
  /** Query response data from API */
  data: QueryResponse | null;
  /** Loading state indicator */
  isLoading: boolean;
  /** Error message if query failed */
  error: string | null;
}

/**
 * Displays the AI response to a legal query
 * Shows loading skeleton while fetching and error alerts when needed
 * @param data - The query response containing query, response, and citations
 * @param isLoading - Whether data is being fetched
 * @param error - Error message to display if query failed
 */
export default function ResponseDisplay({
  data,
  isLoading,
  error,
}: ResponseDisplayProps) {
  // Display error alert if query failed
  if (error) {
    return (
      <Alert severity="error" sx={{ mt: 3 }}>
        {error}
      </Alert>
    );
  }

  // Show loading skeleton while fetching data
  if (isLoading) {
    return (
      <StyledPaper sx={{ p: 4, mt: 3 }}>
        <LoadingSkeleton lines={3} />
      </StyledPaper>
    );
  }

  // Don't render anything if no data
  if (!data) {
    return null;
  }

  return (
    <StyledPaper sx={{ p: 4, mt: 3 }}>
      {/* Question Section */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle2" color={COLORS.textSecondary} sx={{ mb: 1 }}>
          {SEARCH_LABELS.yourQuestion}
        </Typography>
        <Typography variant="h6" color={COLORS.textPrimary}>
          {data.query}
        </Typography>
      </Box>

      {/* Answer Section */}
      <Box>
        <Typography variant="subtitle2" color={COLORS.textSecondary} sx={{ mb: 1 }}>
          {SEARCH_LABELS.answer}
        </Typography>
        <Typography
          variant="body1"
          color={COLORS.textPrimary}
          sx={{
            lineHeight: TYPOGRAPHY.lineHeight.relaxed,
            whiteSpace: 'pre-wrap'
          }}
        >
          {data.response}
        </Typography>
      </Box>
    </StyledPaper>
  );
}