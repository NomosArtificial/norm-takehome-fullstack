/**
 * Reusable loading skeleton component for consistent loading states
 */

import { Skeleton, Stack } from '@mui/material';
import { SIZES, DEFAULTS, SPACING } from '@/constants/theme';

interface LoadingSkeletonProps {
  /** Number of skeleton lines to display */
  lines?: number;
  /** Whether to show a title skeleton */
  showTitle?: boolean;
  /** Custom widths for each line as percentages */
  lineWidths?: string[];
}

/**
 * Displays animated skeleton placeholders while content is loading
 * @param lines - Number of skeleton lines (default: 4)
 * @param showTitle - Whether to show a larger title skeleton
 * @param lineWidths - Custom widths for each line
 */
export default function LoadingSkeleton({
  lines = DEFAULTS.skeletonLines,
  showTitle = true,
  lineWidths = DEFAULTS.skeletonWidths,
}: LoadingSkeletonProps) {
  return (
    <Stack spacing={SPACING.sm}>
      {showTitle && (
        <Skeleton
          variant="text"
          height={SIZES.skeletonTitle}
          width={lineWidths[0]}
          sx={{ mb: SPACING.sm }}
        />
      )}
      {Array.from({ length: lines }).map((_, index) => (
        <Skeleton
          key={index}
          variant="text"
          height={SIZES.skeletonLine}
          width={lineWidths[index + (showTitle ? 1 : 0)] || '100%'}
        />
      ))}
    </Stack>
  );
}