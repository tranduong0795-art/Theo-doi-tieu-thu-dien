import React, { useState, useMemo } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import ChartDataLabels from 'chartjs-plugin-datalabels';
import annotationPlugin from 'chartjs-plugin-annotation';

// Register Chart.js components and plugins
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
  ChartDataLabels,
  annotationPlugin
);

// Helpers
function parseData(input: string): number[] {
  if (!input) return [];
  return input
    .split(/[\s,]+/)
    .filter(val => val.trim() !== '')
    .map(val => parseFloat(val))
    .filter(val => !isNaN(val));
}

function calculateStats(data: number[], threshold: number) {
  if (!data || data.length === 0) return { days: 0, hotDays: 0, maxTemp: 0, overThreshold: 0, severeHot: 0, avgTemp: '0.0' };
  const days = data.length;
  const hotDays = data.filter(d => d >= threshold).length;
  const maxTemp = Math.max(...data);
  const overThreshold = maxTemp - threshold;
  const severeHot = data.filter(d => d >= 40).length;
  const avgTemp = (data.reduce((a, b) => a + b, 0) / days).toFixed(1);
  return { days, hotDays, maxTemp, overThreshold, severeHot, avgTemp };
}

const labels = Array.from({ length: 31 }, (_, i) => i + 1);

export function TemperatureTool() {
  // States
  const [label1, setLabel1] = useState('Tháng 5/2026 (31 ngày)');
  const [dataText1, setDataText1] = useState('30, 33, 28, 25, 30, 32, 31, 27, 28, 30, 30, 32, 35, 38, 37, 35, 30, 31, 31, 32, 33, 37, 41, 41, 43, 43, 41, 37, 36, 33, 37');
  const [hidden1, setHidden1] = useState(false);

  const [label2, setLabel2] = useState('Tháng 6/2026 (30 ngày)');
  const [dataText2, setDataText2] = useState('37, 38, 38, 38, 34, 38, 41, 38, 29, 31, 32, 34, 37, 40, 36, 31, 34, 35, 34, 37, 37, 40, 40, 40, 38, 32, 33, 33, 33, 33');
  const [hidden2, setHidden2] = useState(false);

  const [thresholdLabel, setThresholdLabel] = useState('Ngưỡng Nắng nóng (°C)');
  const [threshold, setThreshold] = useState(35);

  // Parsed data
  const data1 = useMemo(() => parseData(dataText1), [dataText1]);
  const data2 = useMemo(() => parseData(dataText2), [dataText2]);

  // Stats
  const s1 = useMemo(() => calculateStats(data1, threshold), [data1, threshold]);
  const s2 = useMemo(() => calculateStats(data2, threshold), [data2, threshold]);

  const chartData = {
    labels,
    datasets: [
      {
        label: label1,
        data: data1,
        borderColor: '#8B5CF6',
        backgroundColor: '#8B5CF6',
        borderWidth: 2,
        pointRadius: 3,
        pointBackgroundColor: '#8B5CF6',
        pointBorderColor: '#8B5CF6',
        tension: 0,
        hidden: hidden1,
        datalabels: {
          color: '#8B5CF6',
          align: 'bottom' as const,
          anchor: 'center' as const,
          offset: 4,
          font: { weight: 'bold' as const, size: 11 }
        }
      },
      {
        label: label2,
        data: data2,
        borderColor: '#EA580C',
        backgroundColor: '#EA580C',
        borderWidth: 2.5,
        pointRadius: 3,
        pointBackgroundColor: '#EA580C',
        pointBorderColor: '#EA580C',
        tension: 0,
        hidden: hidden2,
        datalabels: {
          color: '#EA580C',
          align: 'top' as const,
          anchor: 'center' as const,
          offset: 4,
          font: { weight: 'bold' as const, size: 11 }
        }
      }
    ]
  };

  const chartOptions: any = {
    devicePixelRatio: 2,
    responsive: true,
    maintainAspectRatio: false,
    layout: {
      padding: { top: 20, right: 20, bottom: 10, left: 10 }
    },
    plugins: {
      legend: { display: false },
      tooltip: {
        enabled: true,
        mode: 'index',
        intersect: false,
        backgroundColor: 'rgba(255, 255, 255, 0.9)',
        titleColor: '#333',
        bodyColor: '#333',
        borderColor: '#e2e8f0',
        borderWidth: 1,
        padding: 10,
        boxPadding: 4,
        usePointStyle: true,
      },
      annotation: {
        annotations: {
          thresholdLine: {
            type: 'line',
            yMin: threshold,
            yMax: threshold,
            borderColor: '#E11D48',
            borderWidth: 1.5,
            borderDash: [5, 5],
            label: {
              content: thresholdLabel.replace('(°C)', `${threshold}°C`),
              display: true,
              position: 'start',
              backgroundColor: 'transparent',
              color: '#E11D48',
              font: { weight: 'bold', size: 13, family: "'Inter', sans-serif" },
              yAdjust: -12,
              xAdjust: 5
            }
          }
        }
      }
    },
    scales: {
      x: {
        grid: { display: false },
        border: { display: true, color: '#94a3b8', width: 1 },
        ticks: { color: '#64748b', font: { size: 11 } }
      },
      y: {
        min: 20,
        max: 45,
        ticks: {
          stepSize: 5,
          color: '#64748b',
          font: { size: 11 },
          callback: (value: any) => value + '°C'
        },
        grid: { color: '#f1f5f9', drawBorder: false },
        border: { display: true, color: '#94a3b8', width: 1 }
      }
    },
    interaction: {
      mode: 'nearest',
      axis: 'x',
      intersect: false
    }
  };

  const formatOver = (val: number) => val > 0 ? `+${val}°C` : `${val}°C`;

  return (
    <div className="temp-tool-wrapper">
      <div className="temp-container">
        {/* Sidebar */}
        <aside className="temp-sidebar temp-glass-panel">
          <div className="temp-sidebar-header">
            <h2>Cài đặt Biểu đồ</h2>
            <p>Nhập số liệu để vẽ đồ thị</p>
          </div>
          
          <div className="temp-input-group">
            <div className="temp-label-wrapper">
              <span className="temp-color-indicator" style={{ backgroundColor: '#8B5CF6' }}></span>
              <input 
                type="text" 
                className="temp-editable-title" 
                value={label1} 
                onChange={e => setLabel1(e.target.value)} 
              />
            </div>
            <textarea 
              placeholder="Nhập các số liệu..." 
              rows={5}
              value={dataText1}
              onChange={e => setDataText1(e.target.value)}
            />
          </div>

          <div className="temp-input-group">
            <div className="temp-label-wrapper">
              <span className="temp-color-indicator" style={{ backgroundColor: '#EA580C' }}></span>
              <input 
                type="text" 
                className="temp-editable-title" 
                value={label2} 
                onChange={e => setLabel2(e.target.value)} 
              />
            </div>
            <textarea 
              placeholder="Nhập các số liệu..." 
              rows={5}
              value={dataText2}
              onChange={e => setDataText2(e.target.value)}
            />
          </div>

          <div className="temp-input-group">
            <div className="temp-label-wrapper">
              <span className="temp-color-indicator" style={{ backgroundColor: '#E11D48' }}></span>
              <input 
                type="text" 
                className="temp-editable-title" 
                value={thresholdLabel} 
                onChange={e => setThresholdLabel(e.target.value)} 
              />
            </div>
            <input 
              type="number" 
              value={threshold} 
              onChange={e => setThreshold(Number(e.target.value))}
              step="1" 
            />
          </div>
        </aside>

        {/* Main Chart Area */}
        <main className="temp-chart-container temp-glass-panel">
          <div className="temp-chart-wrapper">
            <Line data={chartData} options={chartOptions} />
          </div>
          
          {/* Custom Legend */}
          <div className="temp-custom-legend">
            <div className={`temp-legend-item ${hidden1 ? 'hidden' : ''}`} onClick={() => setHidden1(!hidden1)}>
              <span className="temp-legend-line-solid" style={{ backgroundColor: '#8B5CF6' }}></span>
              <span className="temp-legend-text">{label1}</span>
            </div>
            <div className={`temp-legend-item ${hidden2 ? 'hidden' : ''}`} onClick={() => setHidden2(!hidden2)}>
              <span className="temp-legend-line-solid" style={{ backgroundColor: '#EA580C' }}></span>
              <span className="temp-legend-text">{label2}</span>
            </div>
            <div className="temp-legend-item-static">
              <span className="temp-legend-line-dashed"></span>
              <span className="temp-legend-text">{thresholdLabel.replace('(°C)', `${threshold}°C`)}</span>
            </div>
          </div>

          {/* Evaluation Table */}
          <div className="temp-evaluation-table-container">
            <table className="temp-evaluation-table">
              <thead>
                <tr>
                  <th style={{ textAlign: 'left' }}>Chỉ số</th>
                  <th style={{ color: '#8B5CF6' }}>{label1}</th>
                  <th style={{ color: '#EA580C' }}>{label2}</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td style={{ textAlign: 'left', fontWeight: 500 }}>Tổng số ngày</td>
                  <td>{s1.days > 0 ? `${s1.days} ngày` : '-'}</td>
                  <td>{s2.days > 0 ? `${s2.days} ngày` : '-'}</td>
                </tr>
                <tr>
                  <td style={{ textAlign: 'left', fontWeight: 500 }}>Số ngày ≥{threshold}°C</td>
                  <td>{s1.days > 0 ? `${s1.hotDays} ngày` : '-'}</td>
                  <td>{s2.days > 0 ? `${s2.hotDays} ngày` : '-'}</td>
                </tr>
                <tr>
                  <td style={{ textAlign: 'left', fontWeight: 500 }}>Nhiệt độ đỉnh</td>
                  <td>{s1.days > 0 ? `${s1.maxTemp}°C` : '-'}</td>
                  <td>{s2.days > 0 ? `${s2.maxTemp}°C` : '-'}</td>
                </tr>
                <tr>
                  <td style={{ textAlign: 'left', fontWeight: 500 }}>Vượt ngưỡng</td>
                  <td style={{ color: '#8B5CF6', fontWeight: 700 }}>{s1.days > 0 ? formatOver(s1.overThreshold) : '-'}</td>
                  <td style={{ color: '#EA580C', fontWeight: 700 }}>{s2.days > 0 ? formatOver(s2.overThreshold) : '-'}</td>
                </tr>
                <tr style={{ backgroundColor: 'rgba(254, 226, 226, 0.4)' }}>
                  <td style={{ textAlign: 'left', fontWeight: 500 }}>Số ngày ≥40°C</td>
                  <td>{s1.days > 0 ? `${s1.severeHot} ngày` : '-'}</td>
                  <td>{s2.days > 0 ? `${s2.severeHot} ngày` : '-'}</td>
                </tr>
                <tr>
                  <td style={{ textAlign: 'left', fontWeight: 500 }}>Nền nhiệt TB</td>
                  <td style={{ color: (s1.days > 0 && parseFloat(s1.avgTemp) >= threshold) ? '#E11D48' : 'inherit' }}>
                    {s1.days > 0 ? `${s1.avgTemp}°C` : '-'}
                  </td>
                  <td style={{ color: (s2.days > 0 && parseFloat(s2.avgTemp) >= threshold) ? '#E11D48' : 'inherit' }}>
                    {s2.days > 0 ? `${s2.avgTemp}°C` : '-'}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </main>
      </div>
    </div>
  );
}
