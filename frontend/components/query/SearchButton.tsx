/**
 * Search button component with loading state
 */

import { Button, CircularProgress } from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import { COLORS, SIZES, SPACING } from '@/constants/theme';
import { SEARCH_LABELS } from '@/constants/queries';

interface SearchButtonProps {
  /** Whether the button is in loading state */
  isLoading: boolean;
  /** Whether the button should be disabled */
  disabled: boolean;
  /** Button type for form submission */
  type?: 'button' | 'submit' | 'reset';
}

/**
 * Renders a search button with loading indicator
 * @param isLoading - Shows loading spinner when true
 * @param disabled - Disables the button when true
 * @param type - HTML button type (default: 'submit')
 */
export default function SearchButton({
  isLoading,
  disabled,
  type = 'submit',
}: SearchButtonProps) {
  return (
    <Button
      type={type}
      variant="contained"
      disabled={disabled}
      startIcon={isLoading ? <CircularProgress size={SIZES.spinnerSmall} color="inherit" /> : <SearchIcon />}
      sx={{
        backgroundColor: COLORS.primary,
        '&:hover': {
          backgroundColor: COLORS.primaryHover,
        },
        '&:disabled': {
          backgroundColor: COLORS.disabled,
        },
        textTransform: 'none',
        px: SPACING.lg,
      }}
    >
      {isLoading ? SEARCH_LABELS.searching : SEARCH_LABELS.search}
    </Button>
  );
}