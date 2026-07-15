// Register plugins
Chart.register(ChartDataLabels);

let myChart = null;

// Parse input data string into array of numbers
function parseData(input) {
    if (!input) return [];
    // Split by comma, space, or newline
    const rawData = input.split(/[\s,]+/);
    return rawData
        .filter(val => val.trim() !== '')
        .map(val => parseFloat(val))
        .filter(val => !isNaN(val));
}

// Generate X axis labels (1 to 31)
const labels = Array.from({ length: 31 }, (_, i) => i + 1);

function drawChart() {
    const rawMonth5 = document.getElementById('dataMonth5').value;
    const rawMonth6 = document.getElementById('dataMonth6').value;
    const thresholdValue = parseFloat(document.getElementById('threshold').value) || 35;

    const dataMonth5 = parseData(rawMonth5);
    const dataMonth6 = parseData(rawMonth6);

    const ctx = document.getElementById('temperatureChart').getContext('2d');

    if (myChart) {
        myChart.destroy();
    }

    myChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: document.getElementById('labelMonth5').value,
                    data: dataMonth5,
                    borderColor: '#8B5CF6',
                    backgroundColor: '#8B5CF6',
                    borderWidth: 2,
                    pointRadius: 3,
                    pointBackgroundColor: '#8B5CF6',
                    pointBorderColor: '#8B5CF6',
                    tension: 0, // Straight lines
                    datalabels: {
                        color: '#8B5CF6',
                        align: 'bottom',
                        anchor: 'center',
                        offset: 4,
                        font: {
                            weight: 'bold',
                            size: 11
                        }
                    }
                },
                {
                    label: document.getElementById('labelMonth6').value,
                    data: dataMonth6,
                    borderColor: '#EA580C',
                    backgroundColor: '#EA580C',
                    borderWidth: 2.5,
                    pointRadius: 3,
                    pointBackgroundColor: '#EA580C',
                    pointBorderColor: '#EA580C',
                    tension: 0, // Straight lines
                    datalabels: {
                        color: '#EA580C',
                        align: 'top',
                        anchor: 'center',
                        offset: 4,
                        font: {
                            weight: 'bold',
                            size: 11
                        }
                    }
                }
            ]
        },
        options: {
            devicePixelRatio: 4, // Increase rendering resolution for sharper lines/text
            responsive: true,
            maintainAspectRatio: true,
            aspectRatio: 16 / 9,
            layout: {
                padding: {
                    top: 20,
                    right: 20,
                    bottom: 10,
                    left: 10
                }
            },
            plugins: {
                legend: {
                    display: false // We use a custom HTML legend instead
                },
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
                            yMin: thresholdValue,
                            yMax: thresholdValue,
                            borderColor: '#E11D48',
                            borderWidth: 1.5,
                            borderDash: [5, 5],
                            label: {
                                content: document.getElementById('labelThreshold').value.replace('(°C)', `${thresholdValue}°C`),
                                display: true,
                                position: 'start',
                                backgroundColor: 'transparent',
                                color: '#E11D48',
                                font: {
                                    weight: 'bold',
                                    size: 13,
                                    family: "'Inter', sans-serif"
                                },
                                yAdjust: -12,
                                xAdjust: 5
                            }
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        display: false
                    },
                    border: {
                        display: true,
                        color: '#94a3b8',
                        width: 1
                    },
                    ticks: {
                        color: '#64748b',
                        font: {
                            size: 11
                        }
                    }
                },
                y: {
                    min: 20,
                    max: 45,
                    ticks: {
                        stepSize: 5,
                        color: '#64748b',
                        font: {
                            size: 11
                        },
                        callback: function(value) {
                            return value + '°C';
                        }
                    },
                    grid: {
                        color: '#f1f5f9',
                        drawBorder: false,
                    },
                    border: {
                        display: true,
                        color: '#94a3b8',
                        width: 1
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });

    // Update legend UI text to match inputs
    const label5 = document.getElementById('labelMonth5').value;
    const label6 = document.getElementById('labelMonth6').value;
    document.querySelector('.legend-item[data-index="0"] .legend-text').textContent = label5;
    document.querySelector('.legend-item[data-index="1"] .legend-text').textContent = label6;
    
    // threshold label formatting
    const thresholdInputText = document.getElementById('labelThreshold').value;
    document.querySelector('.legend-item-static .legend-text').textContent = thresholdInputText.replace('(°C)', `${thresholdValue}°C`);

    // --- EVALUATION TABLE ---
    document.getElementById('thMonth5').textContent = label5;
    document.getElementById('thMonth6').textContent = label6;
    document.getElementById('label-hot-days').textContent = `Số ngày ≥${thresholdValue}°C`;
    
    const stats = (data) => {
        if (!data || data.length === 0) return { days: 0, hotDays: 0, maxTemp: 0, overThreshold: 0, severeHot: 0, avgTemp: 0 };
        const days = data.length;
        const hotDays = data.filter(d => d >= thresholdValue).length;
        const maxTemp = Math.max(...data);
        const overThreshold = maxTemp - thresholdValue;
        const severeHot = data.filter(d => d >= 40).length;
        const avgTemp = (data.reduce((a, b) => a + b, 0) / days).toFixed(1);
        return { days, hotDays, maxTemp, overThreshold, severeHot, avgTemp };
    };

    const s5 = stats(dataMonth5);
    const s6 = stats(dataMonth6);

    document.getElementById('td-days-5').textContent = s5.days > 0 ? `${s5.days} ngày` : '-';
    document.getElementById('td-days-6').textContent = s6.days > 0 ? `${s6.days} ngày` : '-';

    document.getElementById('td-hot-days-5').textContent = s5.days > 0 ? `${s5.hotDays} ngày` : '-';
    document.getElementById('td-hot-days-6').textContent = s6.days > 0 ? `${s6.hotDays} ngày` : '-';

    document.getElementById('td-max-temp-5').textContent = s5.days > 0 ? `${s5.maxTemp}°C` : '-';
    document.getElementById('td-max-temp-6').textContent = s6.days > 0 ? `${s6.maxTemp}°C` : '-';

    const formatOver = (val) => val > 0 ? `+${val}°C` : `${val}°C`;
    document.getElementById('td-over-threshold-5').textContent = s5.days > 0 ? formatOver(s5.overThreshold) : '-';
    document.getElementById('td-over-threshold-6').textContent = s6.days > 0 ? formatOver(s6.overThreshold) : '-';

    document.getElementById('td-severe-hot-5').textContent = s5.days > 0 ? `${s5.severeHot} ngày` : '-';
    document.getElementById('td-severe-hot-6').textContent = s6.days > 0 ? `${s6.severeHot} ngày` : '-';

    const tdAvg5 = document.getElementById('td-avg-temp-5');
    const tdAvg6 = document.getElementById('td-avg-temp-6');
    tdAvg5.textContent = s5.days > 0 ? `${s5.avgTemp}°C` : '-';
    tdAvg6.textContent = s6.days > 0 ? `${s6.avgTemp}°C` : '-';
    
    tdAvg5.className = (s5.days > 0 && parseFloat(s5.avgTemp) >= thresholdValue) ? 'text-red' : '';
    tdAvg6.className = (s6.days > 0 && parseFloat(s6.avgTemp) >= thresholdValue) ? 'text-red' : '';
}

// Initial draw
drawChart();

// Event listener for button
document.getElementById('drawBtn').addEventListener('click', drawChart);

// Custom Legend Interaction
function toggleDataset(index) {
    if (!myChart) return;
    const meta = myChart.getDatasetMeta(index);
    meta.hidden = meta.hidden === null ? !myChart.data.datasets[index].hidden : null;
    
    // Update legend item UI
    const legendItems = document.querySelectorAll('.legend-item');
    if (meta.hidden) {
        legendItems[index].classList.add('hidden');
    } else {
        legendItems[index].classList.remove('hidden');
    }
    
    myChart.update();
}

// Add event listeners to legend items dynamically
document.querySelectorAll('.legend-item').forEach(item => {
    item.addEventListener('click', function() {
        const index = parseInt(this.getAttribute('data-index'));
        toggleDataset(index);
    });
});
