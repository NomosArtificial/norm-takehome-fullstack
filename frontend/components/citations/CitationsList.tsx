/**
 * Component for displaying a list of legal citations
 */

'use client';

import { Box, Stack } from '@mui/material';
import { Citation } from '@/types';
import { SEARCH_LABELS } from '@/constants/queries';
import { SPACING, DEFAULTS } from '@/constants/theme';
import SectionHeader from '@/components/common/SectionHeader';
import StyledPaper from '@/components/common/StyledPaper';
import LoadingSkeleton from '@/components/common/LoadingSkeleton';
import CitationCard from '@/components/citations/CitationCard';

interface CitationsListProps {
  /** Array of citations to display */
  citations: Citation[];
  /** Whether citations are being loaded */
  isLoading: boolean;
}

/**
 * Displays a list of citations with loading states
 * @param citations - Array of citation objects
 * @param isLoading - Whether data is being fetched
 */
export default function CitationsList({
  citations,
  isLoading,
}: CitationsListProps) {
  // Show loading skeletons while fetching
  if (isLoading) {
    return (
      <Box sx={{ mt: SPACING.lg }}>
        <SectionHeader>{SEARCH_LABELS.sources}</SectionHeader>
        <Stack spacing={SPACING.md}>
          {/* Display skeleton cards while loading */}
          {Array.from({ length: DEFAULTS.loadingCardCount }).map((_, i) => (
            <StyledPaper key={i}>
              <LoadingSkeleton lines={DEFAULTS.loadingCardCount} showTitle={false} />
            </StyledPaper>
          ))}
        </Stack>
      </Box>
    );
  }

  // Don't render if no citations
  if (!citations || citations.length === 0) {
    return null;
  }

  return (
    <Box sx={{ mt: SPACING.lg }}>
      {/* Header with citation count */}
      <SectionHeader count={citations.length}>
        {SEARCH_LABELS.sources}
      </SectionHeader>

      {/* Citation cards */}
      <Stack spacing={SPACING.md}>
        {citations.map((citation, index) => (
          <CitationCard key={index} citation={citation} />
        ))}
      </Stack>
    </Box>
  );
}