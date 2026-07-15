import { useMemo } from 'react';
import {
  ComposedChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

interface CorrelationChartProps {
  data: Array<{
    month: string;
    kwh: number;
    temp: number | null;
  }>;
  isLoading: boolean;
}

export function CorrelationChart({ data, isLoading }: CorrelationChartProps) {
  if (isLoading) {
    return (
      <div className="chart-container" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '400px' }}>
        <p style={{ color: '#64748b' }}>Đang tải biểu đồ...</p>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="chart-container" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '400px' }}>
        <p style={{ color: '#64748b' }}>Chưa có dữ liệu để hiển thị biểu đồ</p>
      </div>
    );
  }

  return (
    <div className="chart-container" style={{ padding: '24px', backgroundColor: 'white', borderRadius: '12px', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)', height: '400px', marginTop: '24px' }}>
      <h3 style={{ margin: '0 0 20px 0', fontSize: '16px', color: '#1e293b' }}>
        Tương quan Tiêu thụ Điện năng và Nhiệt độ
      </h3>
      <ResponsiveContainer width="100%" height="85%">
        <ComposedChart data={data} margin={{ top: 10, right: 20, left: 20, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
          <XAxis 
            dataKey="month" 
            tick={{ fill: '#64748b', fontSize: 12 }} 
            axisLine={false} 
            tickLine={false} 
            dy={10} 
          />
          <YAxis 
            yAxisId="left" 
            tickFormatter={(val) => `${(val / 1000).toLocaleString('vi-VN')}k`} 
            tick={{ fill: '#64748b', fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            dx={-10}
            label={{ value: 'Sản lượng (kWh)', angle: -90, position: 'insideLeft', style: { textAnchor: 'middle', fill: '#64748b', fontSize: 12 } }}
          />
          <YAxis 
            yAxisId="right" 
            orientation="right" 
            tickFormatter={(val) => `${val}°C`} 
            tick={{ fill: '#64748b', fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            dx={10}
            domain={['dataMin - 2', 'dataMax + 2']}
            label={{ value: 'Nhiệt độ (°C)', angle: 90, position: 'insideRight', style: { textAnchor: 'middle', fill: '#64748b', fontSize: 12 } }}
          />
          <Tooltip 
            contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1)' }}
            formatter={(value: any, name: string) => {
              if (name === 'Sản lượng (kWh)') return [Number(value).toLocaleString('vi-VN'), name];
              if (name === 'Nhiệt độ TB (°C)') return [`${value}°C`, name];
              return [value, name];
            }}
          />
          <Legend verticalAlign="top" height={36} wrapperStyle={{ fontSize: '12px' }} />
          <Line 
            yAxisId="left" 
            type="monotone" 
            dataKey="kwh" 
            name="Sản lượng (kWh)" 
            stroke="#3b82f6" 
            strokeWidth={3} 
            dot={{ r: 4, fill: '#3b82f6', strokeWidth: 2, stroke: 'white' }} 
            activeDot={{ r: 6 }} 
          />
          <Line 
            yAxisId="right" 
            type="monotone" 
            dataKey="temp" 
            name="Nhiệt độ TB (°C)" 
            stroke="#f59e0b" 
            strokeWidth={3} 
            dot={{ r: 4, fill: '#f59e0b', strokeWidth: 2, stroke: 'white' }} 
            activeDot={{ r: 6 }} 
            connectNulls={true}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
