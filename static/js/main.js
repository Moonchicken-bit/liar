// 全局变量
let isAnalysisRunning = false;
let analysisInterval = null;
let fpsCounter = 0;
let lastFpsUpdate = Date.now();

// DOM 元素
const startBtn = document.getElementById('start-btn');
const stopBtn = document.getElementById('stop-btn');
const reportBtn = document.getElementById('report-btn');
const statusIndicator = document.getElementById('status-indicator');
const fpsCounterElement = document.getElementById('fps-counter');
const credibilityScore = document.getElementById('credibility-score');
const riskLevel = document.getElementById('risk-level');
const gaugeFill = document.getElementById('gauge-fill');
const notification = document.getElementById('notification');

// 模块状态指示器
const moduleStatuses = {
    eye: document.getElementById('eye-module-status'),
    head: document.getElementById('head-module-status'),
    mouth: document.getElementById('mouth-module-status'),
    body: document.getElementById('body-module-status'),
    voice: document.getElementById('voice-module-status')
};

// 初始化函数
function init() {
    // 添加事件监听器
    startBtn.addEventListener('click', startAnalysis);
    stopBtn.addEventListener('click', stopAnalysis);
    reportBtn.addEventListener('click', generateReport);
    
    // 初始化粒子效果
    initParticles();
    
    // 初始化图表
    initCharts();
    
    // 初始化3D模型
    init3DModels();
    
    console.log('AI撒谎研判系统初始化完成');
}

// 启动分析
async function startAnalysis() {
    try {
        const response = await fetch('/start_analysis', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.status === 'started' || data.status === 'already_running') {
            isAnalysisRunning = true;
            startBtn.disabled = true;
            stopBtn.disabled = false;
            reportBtn.disabled = true; // 分析进行中不能生成报告
            statusIndicator.className = 'status-online';
            statusIndicator.textContent = '系统在线';
            
            // 激活所有模块
            Object.values(moduleStatuses).forEach(status => {
                status.classList.add('active');
            });
            
            // 开始数据更新循环
            startDataUpdateLoop();
            
            // 显示通知
            showNotification('分析系统已启动', 'success');
        } else {
            showNotification('启动失败: ' + data.status, 'error');
        }
    } catch (error) {
        console.error('启动分析时出错:', error);
        showNotification('启动失败: 无法连接到服务器', 'error');
    }
}

// 停止分析
async function stopAnalysis() {
    try {
        const response = await fetch('/stop_analysis', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.status === 'stopped' || data.status === 'not_running') {
            isAnalysisRunning = false;
            startBtn.disabled = false;
            stopBtn.disabled = true;
            reportBtn.disabled = false; // 停止分析后可以生成报告
            statusIndicator.className = 'status-offline';
            statusIndicator.textContent = '系统离线';
            
            // 停用所有模块
            Object.values(moduleStatuses).forEach(status => {
                status.classList.remove('active');
            });
            
            // 停止数据更新循环
            stopDataUpdateLoop();
            
            // 显示通知
            showNotification('分析系统已停止，可以生成报告', 'warning');
        } else {
            showNotification('停止失败: ' + data.status, 'error');
        }
    } catch (error) {
        console.error('停止分析时出错:', error);
        showNotification('停止失败: 无法连接到服务器', 'error');
    }
}

// 生成报告
async function generateReport() {
    try {
        showNotification('正在生成分析报告...', 'info');
        
        const response = await fetch('/generate_report', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            showNotification('分析报告已生成，准备下载...', 'success');
            
            // 自动下载报告
            setTimeout(() => {
                downloadReport(data.report_id);
            }, 1000);
        } else {
            showNotification('报告生成失败: ' + data.message, 'error');
        }
    } catch (error) {
        console.error('生成报告时出错:', error);
        showNotification('报告生成失败: 无法连接到服务器', 'error');
    }
}

// 下载报告
async function downloadReport(reportId) {
    try {
        const response = await fetch(`/download_report/${reportId}`);
        
        if (response.ok) {
            // 创建下载链接
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `analysis_report_${reportId}.html`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            showNotification('报告下载完成', 'success');
        } else {
            const errorData = await response.json();
            showNotification('下载失败: ' + errorData.error, 'error');
        }
    } catch (error) {
        console.error('下载报告时出错:', error);
        showNotification('下载失败: 无法连接到服务器', 'error');
    }
}

// 开始数据更新循环
function startDataUpdateLoop() {
    if (analysisInterval) {
        clearInterval(analysisInterval);
    }
    
    // 每100毫秒更新一次数据 (10Hz)
    analysisInterval = setInterval(updateAnalysisData, 100);
}

// 停止数据更新循环
function stopDataUpdateLoop() {
    if (analysisInterval) {
        clearInterval(analysisInterval);
        analysisInterval = null;
    }
}

// 更新分析数据
async function updateAnalysisData() {
    if (!isAnalysisRunning) return;
    
    try {
        const response = await fetch('/get_analysis_data');
        const data = await response.json();
        
        // 更新FPS计数器
        fpsCounter++;
        const now = Date.now();
        if (now - lastFpsUpdate >= 1000) {
            fpsCounterElement.textContent = `${fpsCounter} FPS`;
            fpsCounter = 0;
            lastFpsUpdate = now;
        }
        
        // 更新可信度评分
        updateCredibilityDashboard(data.credibility);
        
        // 更新各模块数据
        updateEyeModule(data.eye);
        updateHeadModule(data.head);
        updateMouthModule(data.mouth);
        updateBodyModule(data.body);
        updateVoiceModule(data.voice);
        
    } catch (error) {
        console.error('更新数据时出错:', error);
    }
}

// 更新可信度仪表盘
function updateCredibilityDashboard(credibilityData) {
    if (!credibilityData) return;
    
    // 更新分数
    credibilityScore.textContent = credibilityData.score;
    
    // 更新风险等级
    riskLevel.textContent = credibilityData.level;
    
    // 根据风险等级设置颜色
    let color;
    if (credibilityData.score <= 30) {
        color = 'var(--risk-low)';
        riskLevel.style.color = 'var(--risk-low)';
        riskLevel.style.textShadow = '0 0 5px var(--risk-low)';
    } else if (credibilityData.score <= 70) {
        color = 'var(--risk-medium)';
        riskLevel.style.color = 'var(--risk-medium)';
        riskLevel.style.textShadow = '0 0 5px var(--risk-medium)';
    } else {
        color = 'var(--risk-high)';
        riskLevel.style.color = 'var(--risk-high)';
        riskLevel.style.textShadow = '0 0 5px var(--risk-high)';
    }
    
    // 更新贡献度条
    if (credibilityData.contributions) {
        updateContributionBar('eye', credibilityData.contributions.eye);
        updateContributionBar('head', credibilityData.contributions.head);
        updateContributionBar('mouth', credibilityData.contributions.mouth);
        updateContributionBar('body', credibilityData.contributions.body);
        updateContributionBar('voice', credibilityData.contributions.voice);
    }
    
    // 如果分数超过70，触发警报
    if (credibilityData.score > 70) {
        triggerAlert();
    }
}

// 更新贡献度条
function updateContributionBar(module, value) {
    const contributionElement = document.getElementById(`${module}-contribution`);
    const valueElement = contributionElement.nextElementSibling;
    
    // 将值转换为百分比
    const percentage = Math.round(value * 100);
    
    contributionElement.style.width = `${percentage}%`;
    valueElement.textContent = `${percentage}%`;
}

// 更新眼部模块
function updateEyeModule(eyeData) {
    if (!eyeData) return;
    
    // 更新指标值
    document.getElementById('blink-rate').textContent = eyeData.blink_rate.toFixed(1);
    document.getElementById('blink-interval-std').textContent = eyeData.blink_interval_std.toFixed(2);
    document.getElementById('blink-duration').textContent = eyeData.blink_duration_avg.toFixed(3);
    document.getElementById('baseline-deviation').textContent = eyeData.baseline_deviation.toFixed(1);
    
    document.getElementById('gaze-deviation').textContent = eyeData.gaze_deviation_freq.toFixed(2);
    document.getElementById('pupil-change').textContent = eyeData.pupil_change.toFixed(3);
    document.getElementById('eye-movement-speed').textContent = '0.00'; // 模拟数据
    document.getElementById('gaze-stability').textContent = eyeData.gaze_stability.toFixed(2);
    
    // 更新眨眼波形图
    if (charts.blinkChart && eyeData.ear_values) {
        updateLineChart(charts.blinkChart, eyeData.ear_values);
    }
    
    // 如果数据可疑，高亮模块
    if (eyeData.is_suspicious) {
        highlightModule('eye-module-status');
    }
}

// 更新头部模块
function updateHeadModule(headData) {
    if (!headData) return;
    
    // 更新指标值
    document.getElementById('nod-frequency').textContent = headData.nod_frequency.toFixed(2);
    document.getElementById('shake-frequency').textContent = headData.shake_frequency.toFixed(2);
    document.getElementById('movement-smoothness').textContent = headData.movement_smoothness.toFixed(2);
    document.getElementById('is-stiff').textContent = headData.is_stiff ? '是' : '否';
    
    // 更新头部运动波形图
    if (charts.headMovementChart && headData.rotation_history) {
        // 提取三轴数据
        const xData = headData.rotation_history.map(point => point[0]);
        const yData = headData.rotation_history.map(point => point[1]);
        const zData = headData.rotation_history.map(point => point[2]);
        
        updateMultiLineChart(charts.headMovementChart, [xData, yData, zData]);
    }
    
    // 更新3D头部模型
    if (headData.rotation_x !== undefined && headData.rotation_y !== undefined && headData.rotation_z !== undefined) {
        update3DHeadModel(headData.rotation_x, headData.rotation_y, headData.rotation_z);
    }
    
    // 如果数据可疑，高亮模块
    if (headData.is_suspicious) {
        highlightModule('head-module-status');
    }
}

// 更新嘴部模块
function updateMouthModule(mouthData) {
    if (!mouthData) return;
    
    // 更新指标值
    document.getElementById('lip-purse-frequency').textContent = mouthData.lip_purse_frequency.toFixed(1);
    document.getElementById('corner-depress-frequency').textContent = mouthData.corner_depress_frequency.toFixed(1);
    document.getElementById('asymmetric-smile-frequency').textContent = mouthData.asymmetric_smile_frequency.toFixed(1);
    document.getElementById('lip-lick-frequency').textContent = mouthData.lip_lick_frequency.toFixed(1);
    
    // 更新嘴部波形图
    if (charts.mouthChart && mouthData.mar_values && mouthData.asymmetry_values) {
        updateMultiLineChart(charts.mouthChart, [mouthData.mar_values, mouthData.asymmetry_values]);
    }
    
    // 如果数据可疑，高亮模块
    if (mouthData.is_suspicious) {
        highlightModule('mouth-module-status');
    }
}

// 更新身体模块
function updateBodyModule(bodyData) {
    if (!bodyData) return;
    
    // 更新指标值
    document.getElementById('gesture-activity').textContent = bodyData.gesture_activity_index.toFixed(2);
    document.getElementById('self-touch-frequency').textContent = bodyData.self_touch_frequency.toFixed(1);
    document.getElementById('barrier-pose-frequency').textContent = bodyData.barrier_pose_frequency.toFixed(1);
    document.getElementById('orientation-change-frequency').textContent = bodyData.orientation_change_frequency.toFixed(1);
    
    // 更新身体骨架
    updateBodySkeleton(bodyData.joint_angles);
    
    // 更新运动能量热力图
    updateEnergyHeatmap(bodyData.motion_energy);
    
    // 如果数据可疑，高亮模块
    if (bodyData.is_suspicious) {
        highlightModule('body-module-status');
    }
}

// 更新语音模块
function updateVoiceModule(voiceData) {
    if (!voiceData) return;
    
    // 更新指标值
    document.getElementById('pitch-std').textContent = voiceData.pitch_std.toFixed(2);
    document.getElementById('speech-rate-variation').textContent = voiceData.speech_rate_variation.toFixed(2);
    document.getElementById('pause-frequency').textContent = voiceData.pause_frequency.toFixed(1);
    document.getElementById('filler-density').textContent = voiceData.filler_density.toFixed(3);
    
    // 更新语音波形图
    if (charts.voiceChart && voiceData.pitch_values && voiceData.amplitude_values) {
        updateMultiLineChart(charts.voiceChart, [voiceData.pitch_values, voiceData.amplitude_values]);
    }
    
    // 更新文本流
    if (voiceData.transcribed_text) {
        const textStream = document.getElementById('text-stream');
        textStream.innerHTML = `<p>${voiceData.transcribed_text}</p>`;
        textStream.scrollTop = textStream.scrollHeight;
    }
    
    // 如果数据可疑，高亮模块
    if (voiceData.is_suspicious) {
        highlightModule('voice-module-status');
    }
}

// 高亮模块 (可疑性指示)
function highlightModule(moduleId) {
    const moduleElement = document.getElementById(moduleId);
    
    // 添加闪烁效果
    moduleElement.style.backgroundColor = 'var(--danger-color)';
    moduleElement.style.boxShadow = '0 0 10px var(--danger-color)';
    
    // 2秒后恢复
    setTimeout(() => {
        moduleElement.style.backgroundColor = '';
        moduleElement.style.boxShadow = '';
    }, 2000);
}

// 触发警报
function triggerAlert() {
    // 添加全屏闪烁效果
    document.body.classList.add('alert');
    
    // 显示警报通知
    showNotification('警告：检测到高度可疑行为', 'error');
    
    // 2秒后移除效果
    setTimeout(() => {
        document.body.classList.remove('alert');
    }, 2000);
}

// 显示通知
function showNotification(message, type = 'info') {
    notification.textContent = message;
    
    // 根据类型设置样式
    notification.className = 'notification';
    switch (type) {
        case 'success':
            notification.style.background = 'rgba(35, 209, 96, 0.2)';
            notification.style.borderColor = 'var(--success-color)';
            notification.style.boxShadow = '0 0 20px rgba(35, 209, 96, 0.3)';
            break;
        case 'warning':
            notification.style.background = 'rgba(255, 221, 87, 0.2)';
            notification.style.borderColor = 'var(--warning-color)';
            notification.style.boxShadow = '0 0 20px rgba(255, 221, 87, 0.3)';
            break;
        case 'error':
            notification.style.background = 'rgba(255, 56, 96, 0.2)';
            notification.style.borderColor = 'var(--danger-color)';
            notification.style.boxShadow = '0 0 20px rgba(255, 56, 96, 0.3)';
            break;
        default:
            notification.style.background = 'rgba(0, 240, 255, 0.2)';
            notification.style.borderColor = 'var(--primary-color)';
            notification.style.boxShadow = '0 0 20px rgba(0, 240, 255, 0.3)';
    }
    
    // 显示通知
    notification.classList.add('show');
    
    // 3秒后隐藏
    setTimeout(() => {
        notification.classList.remove('show');
    }, 3000);
}

// 模拟更新身体骨架
function updateBodySkeleton(jointAngles) {
    // 这里可以添加实际的骨架更新逻辑
    // 目前只是一个占位函数
}

// 模拟更新能量热力图
function updateEnergyHeatmap(motionEnergy) {
    // 这里可以添加实际的热力图更新逻辑
    // 目前只是一个占位函数
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', init);
