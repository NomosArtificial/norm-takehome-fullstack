/**
 * Theme constants for the Westeros Legal Archives application
 * Centralizes all color values, spacing, and styling constants
 */

export const COLORS = {
  // Primary brand colors
  primary: '#2800D7',        // Norm AI blue
  primaryHover: '#1e00a3',    // Darker blue for hover states

  // Text colors
  textPrimary: '#32343C',     // Main text color
  textSecondary: '#5E6272',   // Secondary/muted text

  // Background colors
  backgroundMain: '#FBFBFB',  // Main app background
  backgroundPaper: 'white',    // Card/paper background

  // Border colors
  border: '#DBDCE1',          // Default border color
  borderFocus: '#2800D7',     // Focused input border

  // Utility colors
  disabled: '#DBDCE1',        // Disabled state color
  hoverBackground: 'rgba(40, 0, 215, 0.04)', // Light hover background
} as const;

export const SPACING = {
  xs: 0.5,
  sm: 1,
  md: 2,
  lg: 3,
  xl: 4,
  xxl: 6,
} as const;

export const TYPOGRAPHY = {
  fontFamily: 'Inter, system-ui, -apple-system, sans-serif',
  lineHeight: {
    relaxed: 1.7,
    normal: 1.6,
  },
} as const;

export const ELEVATION = {
  card: 1,
  modal: 2,
  dropdown: 3,
} as const;

export const SIZES = {
  // Icon sizes
  iconSmall: 20,
  iconMedium: 24,
  iconLarge: 32,

  // Skeleton heights
  skeletonTitle: 30,
  skeletonLine: 20,

  // Loading spinner
  spinnerSmall: 20,

  // Border widths
  borderAccent: 3,

  // Font weights
  fontWeightMedium: 500,
} as const;

export const DEFAULTS = {
  // Loading skeleton defaults
  skeletonLines: 4,
  skeletonWidths: ['60%', '100%', '100%', '80%'] as string[],

  // Query selection
  randomQueryCount: 3,
  exampleQueryPoolSize: 9,

  // Loading cards
  loadingCardCount: 3,
} as const;