/**
 * Individual citation card component
 */

'use client';

import { Box, Typography, Divider, Chip } from '@mui/material';
import GavelIcon from '@mui/icons-material/Gavel';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import { Citation } from '@/types';
import { COLORS, TYPOGRAPHY, SIZES, SPACING } from '@/constants/theme';
import StyledPaper from '@/components/common/StyledPaper';

interface CitationCardProps {
  /** Citation data to display */
  citation: Citation;
}

/**
 * Displays a single legal citation with source, text, and relevance score
 * @param citation - The citation containing source, text, and optional score
 */
export default function CitationCard({ citation }: CitationCardProps) {
  const scorePercentage = citation.score ? Math.round(citation.score * 100) : null;
  const getScoreColor = (score: number) => {
    if (score >= 90) return 'success';
    if (score >= 70) return 'primary';
    if (score >= 50) return 'warning';
    return 'default';
  };

  return (
    <StyledPaper withAccent>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: SPACING.sm }}>
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          <GavelIcon sx={{ color: COLORS.primary, mr: SPACING.sm, fontSize: SIZES.iconSmall }} />
          <Typography variant="subtitle1" fontWeight={SIZES.fontWeightMedium} color={COLORS.textPrimary}>
            {citation.source}
          </Typography>
        </Box>
        {scorePercentage !== null && (
          <Chip
            icon={<TrendingUpIcon />}
            label={`${scorePercentage}% Match`}
            color={getScoreColor(scorePercentage)}
            size="small"
            variant="outlined"
            sx={{ ml: 2 }}
          />
        )}
      </Box>

      <Divider sx={{ my: 1.5 }} />

      <Typography
        variant="body2"
        color={COLORS.textSecondary}
        sx={{
          lineHeight: TYPOGRAPHY.lineHeight.normal,
          fontStyle: 'italic'
        }}
      >
        &ldquo;{citation.text}&rdquo;
      </Typography>
    </StyledPaper>
  );
}