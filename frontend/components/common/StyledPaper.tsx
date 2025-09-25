/**
 * Reusable styled Paper component with consistent styling
 */

import { Paper, PaperProps } from '@mui/material';
import { COLORS, ELEVATION, SPACING, SIZES } from '@/constants/theme';

interface StyledPaperProps extends PaperProps {
  /** Whether to add accent border on the left */
  withAccent?: boolean;
}

/**
 * Paper component with consistent elevation and background
 * @param withAccent - Adds a primary color border on the left
 * @param children - Content to render inside the paper
 * @param sx - Additional MUI sx props
 */
export default function StyledPaper({
  withAccent = false,
  children,
  sx,
  ...props
}: StyledPaperProps) {
  return (
    <Paper
      elevation={ELEVATION.card}
      sx={{
        p: SPACING.lg,
        backgroundColor: COLORS.backgroundPaper,
        ...(withAccent && {
          borderLeft: `${SIZES.borderAccent}px solid ${COLORS.primary}`,
        }),
        ...sx,
      }}
      {...props}
    >
      {children}
    </Paper>
  );
}