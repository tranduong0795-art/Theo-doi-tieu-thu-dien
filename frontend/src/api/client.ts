import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 30_000,
  headers: { 'Content-Type': 'application/json' },
});

export interface MonthlyTrend {
  month: string;
  reading_month: string;
  total_kwh: number | null;
  total_cost: number | null;
  station_count: number;
}

export interface ComparisonResult {
  current_period: string;
  comparison_period: string;
  offset_months: number;
  current_kwh: number | null;
  comparison_kwh: number | null;
  kwh_delta: number | null;
  kwh_delta_pct: number | null;
  current_cost: number | null;
  comparison_cost: number | null;
  cost_delta: number | null;
  cost_delta_pct: number | null;
  current_station_count: number;
  comparison_station_count: number;
}

export interface SummaryResult {
  total_kwh: number | null;
  total_cost: number | null;
  station_count: number;
  meter_count: number;
  date_from: string | null;
  date_to: string | null;
}

export interface FilterParams {
  khu_vuc?: string;
  pop_type?: string;
  province?: string;
  date_from?: string;
  date_to?: string;
}

// Stations API
export const fetchKhuVuc = () =>
  apiClient.get<string[]>('/api/v1/stations/khu-vuc').then(r => r.data);

export const fetchPopTypes = () =>
  apiClient.get<string[]>('/api/v1/stations/pop-types').then(r => r.data);

export const fetchProvinces = () =>
  apiClient.get<string[]>('/api/v1/stations/provinces').then(r => r.data);

// Electricity API
export const fetchTrend = (params: FilterParams) =>
  apiClient.get<MonthlyTrend[]>('/api/v1/electricity/trend', { params }).then(r => r.data);

export const fetchComparison = (
  reference_month: string,
  offset_months: number,
  filters: FilterParams
) =>
  apiClient
    .get<ComparisonResult>('/api/v1/electricity/comparison', {
      params: { reference_month, offset_months, ...filters },
    })
    .then(r => r.data);

export const fetchSummary = (params: FilterParams) =>
  apiClient.get<SummaryResult>('/api/v1/electricity/summary', { params }).then(r => r.data);

export const fetchCorrelation = (params: FilterParams) =>
  apiClient.get<any>('/api/v1/electricity/correlation', { params }).then(r => r.data);

export interface DetailedComparisonItem {
  station_id: number;
  ma_pd: string;
  ten_pop: string | null;
  pop_type: string | null;
  current_kwh: number | null;
  comparison_kwh: number | null;
  delta: number | null;
  delta_pct: number | null;
}

export const fetchDetailedComparison = (
  reference_month: string,
  offset_months: number,
  filters: FilterParams
) =>
  apiClient
    .get<DetailedComparisonItem[]>('/api/v1/electricity/comparison/detailed', {
      params: { reference_month, offset_months, ...filters },
    })
    .then(r => r.data);

export const uploadExcel = (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  return apiClient
    .post<{ success: boolean; stations_count: number; meter_points_count: number; unique_readings_count: number }>(
      '/api/v1/upload/excel',
      formData,
      { headers: { 'Content-Type': 'multipart/form-data' }, timeout: 120_000 }
    )
    .then(r => r.data);
};
