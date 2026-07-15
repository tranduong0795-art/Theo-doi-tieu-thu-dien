/**
 * TREND COLOR CONVENTION — used across the entire dashboard.
 * Increase = RED (consumption up = concern)
 * Decrease = GREEN (consumption down = savings)
 * This constant is the SINGLE SOURCE OF TRUTH. Never repeat this logic elsewhere.
 */
export const TREND_COLORS = {
  increase: '#EF4444',   // red-500
  decrease: '#22C55E',   // green-500
  neutral: '#6B7280',    // gray-500
} as const;

export const CHART_COLORS = {
  currentYear: '#6366F1',  // indigo-500
  prevYear: '#A5B4FC',     // indigo-300
  costLine: '#F59E0B',     // amber-500
  costLinePrev: '#FCD34D', // amber-300
  grid: '#374151',         // gray-700
  axis: '#9CA3AF',         // gray-400
} as const;

export function getTrendColor(delta: number | null | undefined): string {
  if (delta === null || delta === undefined) return TREND_COLORS.neutral;
  if (delta > 0) return TREND_COLORS.increase;
  if (delta < 0) return TREND_COLORS.decrease;
  return TREND_COLORS.neutral;
}

export function getTrendArrow(delta: number | null | undefined): string {
  if (delta === null || delta === undefined) return '—';
  if (delta > 0) return '▲';
  if (delta < 0) return '▼';
  return '→';
}

export function formatPercent(pct: number | null | undefined): string {
  if (pct === null || pct === undefined) return 'N/A';
  return `${Math.abs(pct).toFixed(1)}%`;
}
