/**
 * Empty state component for search history
 */

import { Card, CardContent, Typography } from '@mui/material';
import { History as HistoryIcon } from '@mui/icons-material';
import { COLORS, SPACING } from '@/constants/theme';

interface EmptyHistoryStateProps {
  hasFilter: boolean;
}

/**
 * Display empty state when no history items are available
 */
export default function EmptyHistoryState({ hasFilter }: EmptyHistoryStateProps) {
  return (
    <Card elevation={0} sx={{ textAlign: 'center', py: SPACING.xxl }}>
      <CardContent>
        <HistoryIcon
          sx={{ fontSize: 64, color: COLORS.textSecondary, opacity: 0.5, mb: 2 }}
        />
        <Typography variant="h5" color={COLORS.textSecondary} gutterBottom>
          {hasFilter ? 'No matching searches found' : 'No search history yet'}
        </Typography>
        <Typography variant="body1" color={COLORS.textSecondary}>
          {hasFilter
            ? 'Try adjusting your filter'
            : 'Your search history will appear here'}
        </Typography>
      </CardContent>
    </Card>
  );
}