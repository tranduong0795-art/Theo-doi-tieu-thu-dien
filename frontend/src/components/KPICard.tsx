import { getTrendColor, getTrendArrow, formatPercent } from '../constants/chartColors';

interface KPICardProps {
  label: string;
  value: string | null;
  unit?: string;
  delta?: number | null;
  deltaPercent?: number | null;
  subLabel?: string;
  isLoading?: boolean;
}

export function KPICard({
  label,
  value,
  unit,
  delta,
  deltaPercent,
  subLabel,
  isLoading = false,
}: KPICardProps) {
  const trendColor = getTrendColor(delta);
  const arrow = getTrendArrow(delta);

  return (
    <div className="kpi-card">
      <p className="kpi-label">{label}</p>
      {isLoading ? (
        <div className="kpi-skeleton" />
      ) : value === null ? (
        <p className="kpi-no-data">Không đủ dữ liệu</p>
      ) : (
        <>
          <p className="kpi-value">
            {value}
            {unit && <span className="kpi-unit"> {unit}</span>}
          </p>
          {delta !== undefined && delta !== null && (
            <p className="kpi-delta" style={{ color: trendColor }}>
              {arrow} {formatPercent(deltaPercent)}
              <span className="kpi-delta-abs">
                {' '}({delta > 0 ? '+' : ''}{delta.toLocaleString('vi-VN')})
              </span>
            </p>
          )}
          {subLabel && <p className="kpi-sub">{subLabel}</p>}
        </>
      )}
    </div>
  );
}
