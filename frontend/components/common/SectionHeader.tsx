/**
 * Reusable section header component for consistent typography
 */

import { Typography } from '@mui/material';
import { COLORS } from '@/constants/theme';

interface SectionHeaderProps {
  /** The text to display in the header */
  children: React.ReactNode;
  /** Typography variant to use */
  variant?: 'h3' | 'h4' | 'h5' | 'h6' | 'subtitle1' | 'subtitle2';
  /** Optional count to display in parentheses */
  count?: number;
  /** Additional margin bottom */
  marginBottom?: number;
}

/**
 * Displays a consistent section header with optional count
 * @param children - The header text
 * @param variant - MUI Typography variant (default: 'h6')
 * @param count - Optional count to display
 * @param marginBottom - Bottom margin in theme units (default: 2)
 */
export default function SectionHeader({
  children,
  variant = 'h6',
  count,
  marginBottom = 2,
}: SectionHeaderProps) {
  return (
    <Typography
      variant={variant}
      color={COLORS.textPrimary}
      sx={{ mb: marginBottom }}
    >
      {children}
      {count !== undefined && ` (${count})`}
    </Typography>
  );
}