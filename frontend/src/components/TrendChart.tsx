import {
  ComposedChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import type { MonthlyTrend } from '../api/client';
import { CHART_COLORS } from '../constants/chartColors';

interface TrendChartProps {
  data: MonthlyTrend[];
  isLoading?: boolean;
}

function formatKwh(value: number): string {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(1)}K`;
  return value.toString();
}

function formatVnd(value: number): string {
  if (value >= 1_000_000_000) return `${(value / 1_000_000_000).toFixed(1)}B`;
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`;
  return value.toLocaleString('vi-VN');
}

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tooltip">
      <p className="chart-tooltip-title">{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} style={{ color: p.color }}>
          {p.name}: {p.name.includes('VNĐ') ? formatVnd(p.value) : formatKwh(p.value)}
        </p>
      ))}
    </div>
  );
};

export function TrendChart({ data, isLoading = false }: TrendChartProps) {
  if (isLoading) {
    return <div className="chart-skeleton" />;
  }
  if (!data.length) {
    return <div className="chart-empty">Không đủ dữ liệu để hiển thị biểu đồ</div>;
  }

  return (
    <div className="chart-container">
      <h3 className="chart-title">Xu hướng tiêu thụ điện theo tháng</h3>
      <ResponsiveContainer width="100%" height={360}>
        <ComposedChart data={data} margin={{ top: 10, right: 40, left: 10, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
          <XAxis
            dataKey="month"
            tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
            tickLine={false}
          />
          {/* Left Y-axis: KWh */}
          <YAxis
            yAxisId="kwh"
            tickFormatter={formatKwh}
            tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
            tickLine={false}
            axisLine={false}
            label={{
              value: 'KWh',
              angle: -90,
              position: 'insideLeft',
              fill: CHART_COLORS.axis,
              fontSize: 11,
            }}
          />
          {/* Right Y-axis: VNĐ */}
          <YAxis
            yAxisId="cost"
            orientation="right"
            tickFormatter={formatVnd}
            tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
            tickLine={false}
            axisLine={false}
            label={{
              value: 'VNĐ',
              angle: 90,
              position: 'insideRight',
              fill: CHART_COLORS.axis,
              fontSize: 11,
            }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ color: CHART_COLORS.axis, paddingTop: '16px' }} />
          <Bar
            yAxisId="kwh"
            dataKey="total_kwh"
            name="Sản lượng (KWh)"
            fill={CHART_COLORS.currentYear}
            radius={[4, 4, 0, 0]}
            maxBarSize={40}
          />
          <Line
            yAxisId="cost"
            type="monotone"
            dataKey="total_cost"
            name="Tiền điện (VNĐ)"
            stroke={CHART_COLORS.costLine}
            strokeWidth={2}
            dot={{ fill: CHART_COLORS.costLine, r: 3 }}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
