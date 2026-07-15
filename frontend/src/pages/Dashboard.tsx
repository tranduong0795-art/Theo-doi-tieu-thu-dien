import { useState, useMemo } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { format } from 'date-fns';
import { FilterBar } from '../components/FilterBar';
import { KPICard } from '../components/KPICard';
import { TrendChart } from '../components/TrendChart';
import { ComparisonTable } from '../components/ComparisonTable';
import { UploadModal } from '../components/UploadModal';
import { fetchTrend, fetchComparison, fetchSummary, fetchCorrelation, fetchDetailedComparison } from '../api/client';
import { getTrendColor } from '../constants/chartColors';
import { SyncProgressModal } from '../components/SyncProgressModal';
import { CorrelationChart } from '../components/CorrelationChart';

export function Dashboard() {
  const queryClient = useQueryClient();
  const [isUploadOpen, setIsUploadOpen] = useState(false);
  const [isSyncOpen, setIsSyncOpen] = useState(false);

  // Filter state
  const [khuVuc, setKhuVuc] = useState('');
  const [popType, setPopType] = useState('');
  const today = new Date();
  const [selectedMonth, setSelectedMonth] = useState(
    format(today, 'yyyy-MM')
  );
  const [offsetMonths, setOffsetMonths] = useState(1);

  const filters = useMemo(
    () => ({
      khu_vuc: khuVuc || undefined,
      pop_type: popType || undefined,
    }),
    [khuVuc, popType]
  );

  // Reference date: first day of selected month
  const referenceMonth = selectedMonth + '-01';

  // API queries
  const { data: trend = [], isLoading: trendLoading } = useQuery({
    queryKey: ['trend', filters],
    queryFn: () => fetchTrend(filters),
    staleTime: 2 * 60 * 1000,
  });

  const { data: comparison, isLoading: compLoading } = useQuery({
    queryKey: ['comparison', referenceMonth, offsetMonths, filters],
    queryFn: () => fetchComparison(referenceMonth, offsetMonths, filters),
    staleTime: 2 * 60 * 1000,
  });

  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ['summary', filters],
    queryFn: () => fetchSummary(filters),
    staleTime: 2 * 60 * 1000,
  });

  const { data: correlation = [], isLoading: correlationLoading } = useQuery({
    queryKey: ['correlation', filters],
    queryFn: () => fetchCorrelation(filters),
    staleTime: 2 * 60 * 1000,
  });

  const { data: detailedComparison = [], isLoading: detailedLoading } = useQuery({
    queryKey: ['comparison_detailed', referenceMonth, offsetMonths, filters],
    queryFn: () => fetchDetailedComparison(referenceMonth, offsetMonths, filters),
    staleTime: 2 * 60 * 1000,
  });

  // Find current month data in trend
  const currentMonthData = useMemo(() => {
    const [year, month] = selectedMonth.split('-');
    const label = `${month}/${year}`;
    return trend.find(t => t.month === label) || null;
  }, [trend, selectedMonth]);

  const handleUploadSuccess = () => {
    // Invalidate all queries to force refetch
    queryClient.invalidateQueries({ queryKey: ['trend'] });
    queryClient.invalidateQueries({ queryKey: ['comparison'] });
    queryClient.invalidateQueries({ queryKey: ['summary'] });
  };

  return (
    <div className="dashboard">
      {/* Header */}
      <header className="dashboard-header">
        <div className="header-content" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
          <div>
            <h1 className="dashboard-title">⚡ Giám sát điện năng POP</h1>
            <p className="dashboard-subtitle">
              Hệ thống theo dõi tiêu thụ điện tại các trạm POP
            </p>
          </div>
          <div style={{ display: 'flex', gap: '12px' }}>
            <button 
              onClick={async () => {
                try {
                  setIsSyncOpen(true);
                  await fetch('http://localhost:8000/api/v1/electricity/weather-sync?is_historical=true', { method: 'POST' });
                  // Invalidate correlation query after sync
                  queryClient.invalidateQueries({ queryKey: ['correlation'] });
                } catch (e) {
                  alert('Lỗi khi gọi API');
                  setIsSyncOpen(false);
                }
              }}
              style={{
                padding: '10px 20px',
                backgroundColor: '#3b82f6',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                fontWeight: '600',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 4px 6px -1px rgba(59, 130, 246, 0.3)'
              }}
            >
              ⛅ Đồng bộ thời tiết
            </button>
            <button 
              onClick={() => setIsUploadOpen(true)}
              style={{
                padding: '10px 20px',
                backgroundColor: '#10b981',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                fontWeight: '600',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 4px 6px -1px rgba(16, 185, 129, 0.3)'
              }}
            >
              ☁️ Tải lên dữ liệu
            </button>
          </div>
        </div>
      </header>

      <UploadModal 
        isOpen={isUploadOpen} 
        onClose={() => setIsUploadOpen(false)} 
        onSuccess={handleUploadSuccess} 
      />

      <SyncProgressModal
        isOpen={isSyncOpen}
        onClose={() => setIsSyncOpen(false)}
      />

      {/* Filters */}
      <section className="section">
        <FilterBar
          selectedKhuVuc={khuVuc}
          selectedPopType={popType}
          selectedMonth={selectedMonth}
          offsetMonths={offsetMonths}
          onKhuVucChange={setKhuVuc}
          onPopTypeChange={setPopType}
          onMonthChange={setSelectedMonth}
          onOffsetChange={setOffsetMonths}
        />
      </section>

      {/* KPI Cards */}
      <section className="section">
        <div className="kpi-grid">
          <KPICard
            label="Tổng sản lượng (tháng hiện tại)"
            value={currentMonthData?.total_kwh?.toLocaleString('vi-VN') ?? null}
            unit="kWh"
            delta={comparison?.kwh_delta ?? null}
            deltaPercent={comparison?.kwh_delta_pct ?? null}
            subLabel={`Kỳ so sánh: ${comparison?.comparison_period ?? '...'}`}
            isLoading={trendLoading || compLoading}
          />
          <KPICard
            label="Tổng tiền điện (tháng hiện tại)"
            value={currentMonthData?.total_cost?.toLocaleString('vi-VN') ?? null}
            unit="₫"
            delta={comparison?.cost_delta ?? null}
            deltaPercent={comparison?.cost_delta_pct ?? null}
            subLabel={`Kỳ so sánh: ${comparison?.comparison_period ?? '...'}`}
            isLoading={trendLoading || compLoading}
          />
          <KPICard
            label="Số trạm hoạt động"
            value={summary?.station_count?.toString() ?? null}
            subLabel={`${summary?.meter_count ?? '—'} điểm đo`}
            isLoading={summaryLoading}
          />
          <KPICard
            label="Tổng sản lượng toàn kỳ"
            value={summary?.total_kwh?.toLocaleString('vi-VN') ?? null}
            unit="kWh"
            subLabel={
              summary?.date_from && summary?.date_to
                ? `${summary.date_from} → ${summary.date_to}`
                : undefined
            }
            isLoading={summaryLoading}
          />
        </div>
      </section>

      {/* Trend Chart */}
      <section className="section">
        <TrendChart data={trend} isLoading={trendLoading} />
      </section>

      {/* Correlation Chart */}
      <section className="section">
        <CorrelationChart data={correlation} isLoading={correlationLoading} />
      </section>

      {/* Comparison Table */}
      <section className="section">
        <ComparisonTable 
          data={comparison ?? null} 
          isLoading={compLoading} 
          detailedData={detailedComparison}
          isDetailedLoading={detailedLoading}
        />
      </section>
    </div>
  );
}
