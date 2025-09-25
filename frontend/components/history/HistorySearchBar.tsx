/**
 * Search bar component for filtering history items
 */

import { Box, TextField, InputAdornment, Button } from '@mui/material';
import { Search as SearchIcon, Clear as ClearIcon } from '@mui/icons-material';
import { SPACING } from '@/constants/theme';

interface HistorySearchBarProps {
  searchFilter: string;
  onSearchChange: (value: string) => void;
  hasItems: boolean;
  onClearAll: () => void;
}

/**
 * Search and actions bar for history page
 */
export default function HistorySearchBar({
  searchFilter,
  onSearchChange,
  hasItems,
  onClearAll,
}: HistorySearchBarProps) {
  return (
    <Box sx={{ mb: SPACING.xl, display: 'flex', gap: SPACING.md }}>
      <TextField
        fullWidth
        variant="outlined"
        placeholder="Filter history..."
        value={searchFilter}
        onChange={(e) => onSearchChange(e.target.value)}
        InputProps={{
          startAdornment: (
            <InputAdornment position="start">
              <SearchIcon color="action" />
            </InputAdornment>
          ),
        }}
      />
      {hasItems && (
        <Button
          variant="outlined"
          color="error"
          startIcon={<ClearIcon />}
          onClick={onClearAll}
          sx={{ whiteSpace: 'nowrap' }}
        >
          Clear All
        </Button>
      )}
    </Box>
  );
}