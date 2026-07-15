import { useQuery } from '@tanstack/react-query';
import { fetchKhuVuc, fetchPopTypes } from '../api/client';

const OFFSET_OPTIONS = [
  { value: 1, label: 'So với tháng trước' },
  { value: 3, label: 'So với 3 tháng trước' },
  { value: 6, label: 'So với 6 tháng trước' },
  { value: 12, label: 'So với cùng kỳ năm trước' },
];

interface FilterBarProps {
  selectedKhuVuc: string;
  selectedPopType: string;
  selectedMonth: string;
  offsetMonths: number;
  onKhuVucChange: (v: string) => void;
  onPopTypeChange: (v: string) => void;
  onMonthChange: (v: string) => void;
  onOffsetChange: (v: number) => void;
}

export function FilterBar({
  selectedKhuVuc,
  selectedPopType,
  selectedMonth,
  offsetMonths,
  onKhuVucChange,
  onPopTypeChange,
  onMonthChange,
  onOffsetChange,
}: FilterBarProps) {
  const { data: khuVucList = [] } = useQuery({
    queryKey: ['khu-vuc'],
    queryFn: fetchKhuVuc,
    staleTime: 5 * 60 * 1000,
  });

  const { data: popTypes = [] } = useQuery({
    queryKey: ['pop-types'],
    queryFn: fetchPopTypes,
    staleTime: 5 * 60 * 1000,
  });

  return (
    <div className="filter-bar">
      <div className="filter-group">
        <label htmlFor="filter-khu-vuc">Khu vực</label>
        <select
          id="filter-khu-vuc"
          value={selectedKhuVuc}
          onChange={e => onKhuVucChange(e.target.value)}
        >
          <option value="">Tất cả khu vực</option>
          {khuVucList.map(kv => (
            <option key={kv} value={kv}>{kv}</option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="filter-pop-type">Loại POP</label>
        <select
          id="filter-pop-type"
          value={selectedPopType}
          onChange={e => onPopTypeChange(e.target.value)}
        >
          <option value="">Tất cả loại POP</option>
          {popTypes.map(pt => (
            <option key={pt} value={pt}>{pt}</option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="filter-month">Tháng tham chiếu</label>
        <select
          id="filter-month"
          value={selectedMonth}
          onChange={e => onMonthChange(e.target.value)}
        >
          <option value="2026-07">Tháng 07/2026</option>
          <option value="2026-06">Tháng 06/2026</option>
          <option value="2026-05">Tháng 05/2026</option>
          <option value="2026-04">Tháng 04/2026</option>
          <option value="2026-03">Tháng 03/2026</option>
          <option value="2026-02">Tháng 02/2026</option>
          <option value="2026-01">Tháng 01/2026</option>
          <option value="2025-12">Tháng 12/2025</option>
          <option value="2025-11">Tháng 11/2025</option>
          <option value="2025-10">Tháng 10/2025</option>
          <option value="2025-09">Tháng 09/2025</option>
          <option value="2025-08">Tháng 08/2025</option>
          <option value="2025-07">Tháng 07/2025</option>
          <option value="2025-06">Tháng 06/2025</option>
          <option value="2025-05">Tháng 05/2025</option>
          <option value="2025-04">Tháng 04/2025</option>
          <option value="2025-03">Tháng 03/2025</option>
          <option value="2025-02">Tháng 02/2025</option>
          <option value="2025-01">Tháng 01/2025</option>
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="filter-offset">Kỳ so sánh</label>
        <select
          id="filter-offset"
          value={offsetMonths}
          onChange={e => onOffsetChange(Number(e.target.value))}
        >
          {OFFSET_OPTIONS.map(o => (
            <option key={o.value} value={o.value}>{o.label}</option>
          ))}
        </select>
      </div>
    </div>
  );
}
