import type { ComparisonResult, DetailedComparisonItem } from '../api/client';
import { getTrendColor, getTrendArrow } from '../constants/chartColors';

interface ComparisonTableProps {
  data: ComparisonResult | null;
  isLoading?: boolean;
  detailedData?: DetailedComparisonItem[];
  isDetailedLoading?: boolean;
}

function formatKwh(v: number | null): string {
  if (v === null) return '—';
  return v.toLocaleString('vi-VN') + ' kWh';
}

function formatVnd(v: number | null): string {
  if (v === null) return '—';
  return v.toLocaleString('vi-VN') + ' ₫';
}

export function ComparisonTable({ data, isLoading = false, detailedData = [], isDetailedLoading = false }: ComparisonTableProps) {
  if (isLoading) return <div className="table-skeleton" />;
  if (!data) return <div className="table-empty">Không đủ dữ liệu để so sánh</div>;

  const kwhColor = getTrendColor(data.kwh_delta);
  const kwhArrow = getTrendArrow(data.kwh_delta);
  const costColor = getTrendColor(data.cost_delta);
  const costArrow = getTrendArrow(data.cost_delta);

  // Group detailed data by pop_type
  const groupedData: Record<string, DetailedComparisonItem[]> = {};
  detailedData.forEach(item => {
    const type = item.pop_type || 'Khác';
    if (!groupedData[type]) groupedData[type] = [];
    groupedData[type].push(item);
  });

  return (
    <div className="comparison-table-wrapper">
      <h3 className="chart-title">So sánh kỳ: {data.current_period} / {data.comparison_period}</h3>
      <table className="comparison-table" style={{ marginBottom: '32px' }}>
        <thead>
          <tr>
            <th>Chỉ số</th>
            <th>{data.current_period}</th>
            <th>{data.comparison_period}</th>
            <th>Chênh lệch</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Sản lượng (KWh)</td>
            <td>{formatKwh(data.current_kwh)}</td>
            <td>{formatKwh(data.comparison_kwh)}</td>
            <td style={{ color: kwhColor }}>
              {kwhArrow} {data.kwh_delta !== null ? Math.abs(data.kwh_delta).toLocaleString('vi-VN') : '—'}
              {data.kwh_delta_pct !== null && (
                <span> ({Math.abs(data.kwh_delta_pct).toFixed(1)}%)</span>
              )}
            </td>
          </tr>
          <tr>
            <td>Chi phí ước tính</td>
            <td>{formatVnd(data.current_cost)}</td>
            <td>{formatVnd(data.comparison_cost)}</td>
            <td style={{ color: costColor }}>
              {costArrow} {data.cost_delta !== null ? Math.abs(data.cost_delta).toLocaleString('vi-VN') : '—'}
              {data.cost_delta_pct !== null && (
                <span> ({Math.abs(data.cost_delta_pct).toFixed(1)}%)</span>
              )}
            </td>
          </tr>
          <tr>
            <td>Số trạm</td>
            <td>{data.current_station_count}</td>
            <td>{data.comparison_station_count}</td>
            <td style={{ color: getTrendColor(data.current_station_count - data.comparison_station_count) }}>
              {data.current_station_count - data.comparison_station_count > 0 ? '+' : ''}
              {data.current_station_count - data.comparison_station_count}
            </td>
          </tr>
        </tbody>
      </table>

      <h3 className="chart-title" style={{ marginTop: '16px' }}>Chi tiết Sản lượng theo Từng Trạm</h3>
      {isDetailedLoading ? (
        <p style={{ color: '#64748b', fontSize: '14px', textAlign: 'center' }}>Đang tải chi tiết...</p>
      ) : detailedData.length === 0 ? (
        <p style={{ color: '#64748b', fontSize: '14px', textAlign: 'center' }}>Không có dữ liệu chi tiết</p>
      ) : (
        <div style={{ maxHeight: '500px', overflowY: 'auto', border: '1px solid #e2e8f0', borderRadius: '8px' }}>
          <table className="comparison-table" style={{ margin: 0, width: '100%', borderCollapse: 'collapse' }}>
            <thead style={{ position: 'sticky', top: 0, backgroundColor: '#f8fafc', zIndex: 1, color: '#334155' }}>
              <tr>
                <th style={{ padding: '12px 16px', borderBottom: '1px solid #e2e8f0' }}>Trạm POP</th>
                <th style={{ padding: '12px 16px', borderBottom: '1px solid #e2e8f0', textAlign: 'right' }}>{data.current_period} (kWh)</th>
                <th style={{ padding: '12px 16px', borderBottom: '1px solid #e2e8f0', textAlign: 'right' }}>{data.comparison_period} (kWh)</th>
                <th style={{ padding: '12px 16px', borderBottom: '1px solid #e2e8f0', textAlign: 'right' }}>Chênh lệch</th>
              </tr>
            </thead>
            {Object.keys(groupedData).sort().map(type => (
              <tbody key={type}>
                <tr style={{ backgroundColor: '#f1f5f9' }}>
                  <td colSpan={4} style={{ padding: '8px 16px', fontWeight: 'bold', color: '#334155' }}>
                    Loại: {type} ({groupedData[type].length} trạm)
                  </td>
                </tr>
                {groupedData[type].map(item => {
                  const deltaColor = getTrendColor(item.delta);
                  const deltaArrow = getTrendArrow(item.delta);
                  const isSpike = item.delta_pct !== null && item.delta_pct > 20;
                  
                  return (
                    <tr key={item.station_id} style={{ backgroundColor: isSpike ? '#fef2f2' : 'white', borderBottom: '1px solid #f1f5f9' }}>
                      <td style={{ padding: '12px 16px' }}>
                        <div style={{ fontWeight: 500, color: '#0f172a' }}>{item.ma_pd}</div>
                        <div style={{ fontSize: '12px', color: '#64748b' }}>{item.ten_pop || 'Chưa cập nhật tên'}</div>
                      </td>
                      <td style={{ padding: '12px 16px', textAlign: 'right', color: '#0f172a' }}>{item.current_kwh ? Number(item.current_kwh).toLocaleString('vi-VN') : '—'}</td>
                      <td style={{ padding: '12px 16px', textAlign: 'right', color: '#0f172a' }}>{item.comparison_kwh ? Number(item.comparison_kwh).toLocaleString('vi-VN') : '—'}</td>
                      <td style={{ padding: '12px 16px', textAlign: 'right', color: deltaColor, fontWeight: isSpike ? 600 : 400 }}>
                        {deltaArrow} {item.delta !== null ? Math.abs(item.delta).toLocaleString('vi-VN') : '—'}
                        {item.delta_pct !== null && (
                          <span style={{ marginLeft: '4px' }}>({Math.abs(item.delta_pct).toFixed(1)}%)</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            ))}
          </table>
        </div>
      )}
    </div>
  );
}
