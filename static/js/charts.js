// 图表全局配置
Chart.defaults.color = 'rgba(224, 224, 255, 0.7)';
Chart.defaults.font.family = "'Rajdhani', 'Source Han Sans CN', sans-serif";
Chart.defaults.scale.grid.color = 'rgba(0, 240, 255, 0.1)';
Chart.defaults.scale.ticks.color = 'rgba(224, 224, 255, 0.7)';

// 全局图表对象
const charts = {
    blinkChart: null,
    headMovementChart: null,
    mouthChart: null,
    voiceChart: null
};

// 初始化所有图表
function initCharts() {
    initBlinkChart();
    initHeadMovementChart();
    initMouthChart();
    initVoiceChart();
    
    console.log('所有图表初始化完成');
}

// 初始化眨眼波形图
function initBlinkChart() {
    const ctx = document.getElementById('blink-chart').getContext('2d');
    
    charts.blinkChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: Array(30).fill(''),
            datasets: [{
                label: '眨眼强度',
                data: Array(30).fill(0.3),
                borderColor: 'rgba(0, 240, 255, 1)',
                backgroundColor: 'rgba(0, 240, 255, 0.1)',
                borderWidth: 2,
                tension: 0.4,
                fill: true,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 0
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    enabled: false
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    display: true,
                    min: 0,
                    max: 0.5,
                    ticks: {
                        stepSize: 0.1
                    }
                }
            }
        }
    });
}

// 初始化头部运动波形图
function initHeadMovementChart() {
    const ctx = document.getElementById('head-movement-chart').getContext('2d');
    
    charts.headMovementChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: Array(30).fill(''),
            datasets: [
                {
                    label: 'X轴',
                    data: Array(30).fill(0),
                    borderColor: 'rgba(0, 240, 255, 1)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0
                },
                {
                    label: 'Y轴',
                    data: Array(30).fill(0),
                    borderColor: 'rgba(255, 0, 255, 1)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0
                },
                {
                    label: 'Z轴',
                    data: Array(30).fill(0),
                    borderColor: 'rgba(255, 204, 0, 1)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 0
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        boxWidth: 12,
                        font: {
                            size: 10
                        }
                    }
                },
                tooltip: {
                    enabled: false
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    display: true,
                    min: -0.1,
                    max: 0.1,
                    ticks: {
                        stepSize: 0.05
                    }
                }
            }
        }
    });
}

// 初始化嘴部波形图
function initMouthChart() {
    const ctx = document.getElementById('mouth-chart').getContext('2d');
    
    charts.mouthChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: Array(30).fill(''),
            datasets: [
                {
                    label: '张嘴幅度',
                    data: Array(30).fill(0.3),
                    borderColor: 'rgba(0, 240, 255, 1)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0
                },
                {
                    label: '不对称性',
                    data: Array(30).fill(0.1),
                    borderColor: 'rgba(255, 0, 255, 1)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 0
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        boxWidth: 12,
                        font: {
                            size: 10
                        }
                    }
                },
                tooltip: {
                    enabled: false
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    display: true,
                    min: 0,
                    max: 1,
                    ticks: {
                        stepSize: 0.2
                    }
                }
            }
        }
    });
}

// 初始化语音波形图
function initVoiceChart() {
    const ctx = document.getElementById('voice-chart').getContext('2d');
    
    charts.voiceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: Array(30).fill(''),
            datasets: [
                {
                    label: '音高',
                    data: Array(30).fill(220),
                    borderColor: 'rgba(0, 240, 255, 1)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0,
                    yAxisID: 'y'
                },
                {
                    label: '振幅',
                    data: Array(30).fill(0.7),
                    borderColor: 'rgba(255, 0, 255, 1)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 0,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 0
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        boxWidth: 12,
                        font: {
                            size: 10
                        }
                    }
                },
                tooltip: {
                    enabled: false
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    min: 100,
                    max: 300,
                    ticks: {
                        stepSize: 50
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    min: 0,
                    max: 1,
                    grid: {
                        drawOnChartArea: false
                    },
                    ticks: {
                        stepSize: 0.2
                    }
                }
            }
        }
    });
}

// 更新线图数据
function updateLineChart(chart, newData) {
    if (!chart || !newData || newData.length === 0) return;
    
    // 更新数据
    chart.data.datasets[0].data = newData;
    
    // 更新图表
    chart.update();
}

// 更新多线图数据
function updateMultiLineChart(chart, newDataArray) {
    if (!chart || !newDataArray || newDataArray.length === 0) return;
    
    // 更新每条线的数据
    for (let i = 0; i < newDataArray.length && i < chart.data.datasets.length; i++) {
        chart.data.datasets[i].data = newDataArray[i];
    }
    
    // 更新图表
    chart.update();
}
