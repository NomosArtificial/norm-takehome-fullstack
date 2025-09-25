/**
 * Component for displaying example query chips
 */

import { useState, useEffect } from 'react';
import { Box, Typography, Stack, Chip } from '@mui/material';
import { COLORS, SPACING, DEFAULTS } from '@/constants/theme';
import { getRandomExampleQueries, SEARCH_LABELS } from '@/constants/queries';

interface ExampleChipsProps {
  /** Callback when an example chip is clicked */
  onExampleClick: (example: string) => void;
  /** Whether the chips should be disabled */
  disabled: boolean;
}

/**
 * Displays clickable example query chips
 * Randomly selects 3 queries from a pool of 9 on each mount
 * @param onExampleClick - Handler for when a chip is clicked
 * @param disabled - Whether the chips are disabled
 */
export default function ExampleChips({
  onExampleClick,
  disabled,
}: ExampleChipsProps) {
  // Store the random queries in state to prevent re-randomization on re-renders
  const [exampleQueries, setExampleQueries] = useState<string[]>([]);

  useEffect(() => {
    // Select random queries when component mounts
    setExampleQueries(getRandomExampleQueries(DEFAULTS.randomQueryCount));
  }, []);

  return (
    <Box>
      <Typography variant="body2" color={COLORS.textSecondary} sx={{ mb: SPACING.sm }}>
        {SEARCH_LABELS.tryAsking}
      </Typography>
      <Stack direction="row" spacing={SPACING.sm} flexWrap="wrap" useFlexGap>
        {exampleQueries.map((example, idx) => (
          <Chip
            key={idx}
            label={example}
            variant="outlined"
            onClick={() => onExampleClick(example)}
            disabled={disabled}
            sx={{
              color: COLORS.textSecondary,
              borderColor: COLORS.border,
              '&:hover': {
                borderColor: COLORS.primary,
                color: COLORS.primary,
                backgroundColor: COLORS.hoverBackground,
              },
              cursor: 'pointer',
              mb: SPACING.sm,
            }}
          />
        ))}
      </Stack>
    </Box>
  );
}