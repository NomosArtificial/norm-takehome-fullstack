/**
 * History page header component
 */

import { Box, Typography } from '@mui/material';
import { History as HistoryIcon } from '@mui/icons-material';
import { COLORS, SPACING } from '@/constants/theme';

/**
 * Header section for the history page
 */
export default function HistoryHeader() {
  return (
    <Box sx={{ mb: SPACING.xxl }}>
      <Box sx={{ display: 'flex', alignItems: 'center', mb: SPACING.md }}>
        <HistoryIcon sx={{ fontSize: 40, mr: 2, color: COLORS.primary }} />
        <Typography
          variant="h3"
          component="h1"
          color={COLORS.textPrimary}
          fontWeight="bold"
        >
          Search History
        </Typography>
      </Box>
      <Typography variant="h6" color={COLORS.textSecondary}>
        View and manage your past legal searches
      </Typography>
    </Box>
  );
}