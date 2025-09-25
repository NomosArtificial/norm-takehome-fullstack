/**
 * Reusable search history card component
 */

import {
  Card,
  CardContent,
  Box,
  Typography,
  IconButton,
  Chip,
} from '@mui/material';
import {
  Delete as DeleteIcon,
  AccessTime as AccessTimeIcon,
} from '@mui/icons-material';
import { COLORS, SPACING } from '@/constants/theme';
import { formatRelativeTime, formatCitationCount } from '@/utils/formatters';
import type { SearchHistory } from '@/types';

interface SearchHistoryCardProps {
  search: SearchHistory;
  onLoad: (id: string) => void;
  onRemove: (id: string) => void;
}

/**
 * Individual search history card
 */
export default function SearchHistoryCard({ search, onLoad, onRemove }: SearchHistoryCardProps) {
  return (
    <Card
      elevation={1}
      sx={{
        transition: 'all 0.2s',
        cursor: 'pointer',
        '&:hover': {
          boxShadow: 3,
          transform: 'translateY(-2px)',
        },
      }}
      onClick={() => onLoad(search.id)}
    >
      <CardContent>
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-start',
          }}
        >
          <Box sx={{ flex: 1, pr: 2 }}>
            {/* Query Title */}
            <Typography
              variant="h6"
              gutterBottom
              sx={{ fontWeight: 600, color: 'black' }}
            >
              {search.query}
            </Typography>

            {/* Response Preview */}
            <Typography
              variant="body2"
              color={COLORS.textSecondary}
              sx={{
                mb: 1,
                display: '-webkit-box',
                WebkitLineClamp: 2,
                WebkitBoxOrient: 'vertical',
                overflow: 'hidden',
              }}
            >
              {search.response.response}
            </Typography>

            {/* Metadata Row */}
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <AccessTimeIcon sx={{ fontSize: 16, color: COLORS.textSecondary }} />
              <Typography variant="caption" color={COLORS.textSecondary}>
                {formatRelativeTime(search.timestamp)}
              </Typography>
              {search.response.citations.length > 0 && (
                <Chip
                  size="small"
                  label={formatCitationCount(search.response.citations.length)}
                  color="primary"
                  variant="outlined"
                />
              )}
            </Box>
          </Box>

          {/* Delete Button */}
          <IconButton
            onClick={(e) => {
              e.stopPropagation();
              onRemove(search.id);
            }}
            color="error"
            size="small"
            sx={{ ml: 1 }}
            aria-label={`Delete search: ${search.query}`}
          >
            <DeleteIcon />
          </IconButton>
        </Box>
      </CardContent>
    </Card>
  );
}