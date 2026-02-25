"""
分析报告生成器
整合多模态分析结果，生成详细的分析报告

功能：
1. 收集所有分析模块的数据
2. 生成HTML格式的详细报告
3. 支持PDF导出
4. 包含图表和可视化
"""

import os
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import numpy as np
from jinja2 import Template
import base64
import io
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端


class ReportGenerator:
    def __init__(self):
        """初始化报告生成器"""
        self.analysis_data = {
            "eye": {},
            "head": {},
            "mouth": {},
            "body": {},
            "voice": {},
            "credibility": {}
        }
        self.session_start_time = None
        self.session_end_time = None
        self.report_id = None
        
    def start_session(self):
        """开始分析会话"""
        self.session_start_time = datetime.now()
        self.report_id = f"report_{int(time.time())}"
        
    def end_session(self):
        """结束分析会话"""
        self.session_end_time = datetime.now()
        
    def update_analysis_data(self, analysis_results: Dict):
        """更新分析数据"""
        self.analysis_data.update(analysis_results)
        
    def get_session_duration(self) -> str:
        """获取会话持续时间"""
        if self.session_start_time and self.session_end_time:
            duration = self.session_end_time - self.session_start_time
            return str(duration).split('.')[0]  # 去掉微秒
        elif self.session_start_time:
            duration = datetime.now() - self.session_start_time
            return str(duration).split('.')[0]
        return "未知"
        
    def generate_charts(self) -> Dict[str, str]:
        """生成图表并转换为base64编码"""
        charts = {}
        
        try:
            # 1. 可信度评分趋势图
            if self.analysis_data.get("credibility", {}).get("score_history"):
                plt.figure(figsize=(10, 6))
                scores = self.analysis_data["credibility"]["score_history"]
                plt.plot(range(len(scores)), scores, 'b-', linewidth=2)
                plt.title('可信度评分趋势', fontsize=14, fontweight='bold')
                plt.xlabel('时间点')
                plt.ylabel('可信度评分')
                plt.grid(True, alpha=0.3)
                plt.ylim(0, 100)
                
                # 添加风险等级区域
                plt.axhspan(0, 30, alpha=0.2, color='green', label='低风险')
                plt.axhspan(30, 70, alpha=0.2, color='yellow', label='疑似撒谎')
                plt.axhspan(70, 100, alpha=0.2, color='red', label='高度疑似撒谎')
                plt.legend()
                
                # 转换为base64
                buffer = io.BytesIO()
                plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
                buffer.seek(0)
                charts['credibility_trend'] = base64.b64encode(buffer.getvalue()).decode()
                plt.close()
            
            # 2. 各模块贡献度饼图
            if self.analysis_data.get("credibility", {}).get("contributions"):
                plt.figure(figsize=(8, 8))
                contributions = self.analysis_data["credibility"]["contributions"]
                labels = ['眼部行为', '头部运动', '嘴部表情', '肢体语言', '语音特征']
                sizes = [
                    contributions.get("eye", 0),
                    contributions.get("head", 0),
                    contributions.get("mouth", 0),
                    contributions.get("body", 0),
                    contributions.get("voice", 0)
                ]
                colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc']
                
                # 过滤掉为0的值
                filtered_data = [(label, size, color) for label, size, color in zip(labels, sizes, colors) if size > 0]
                if filtered_data:
                    labels, sizes, colors = zip(*filtered_data)
                    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
                    plt.title('各模块风险贡献度', fontsize=14, fontweight='bold')
                    
                    buffer = io.BytesIO()
                    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
                    buffer.seek(0)
                    charts['contributions'] = base64.b64encode(buffer.getvalue()).decode()
                plt.close()
            
            # 3. 眼部行为分析图
            if self.analysis_data.get("eye", {}).get("ear_values"):
                plt.figure(figsize=(12, 4))
                ear_values = self.analysis_data["eye"]["ear_values"]
                plt.subplot(1, 2, 1)
                plt.plot(range(len(ear_values)), ear_values, 'g-', linewidth=1)
                plt.title('眼部纵横比(EAR)变化', fontsize=12)
                plt.xlabel('时间点')
                plt.ylabel('EAR值')
                plt.grid(True, alpha=0.3)
                
                plt.subplot(1, 2, 2)
                plt.hist(ear_values, bins=20, alpha=0.7, color='green')
                plt.title('EAR值分布', fontsize=12)
                plt.xlabel('EAR值')
                plt.ylabel('频次')
                plt.grid(True, alpha=0.3)
                
                buffer = io.BytesIO()
                plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
                buffer.seek(0)
                charts['eye_analysis'] = base64.b64encode(buffer.getvalue()).decode()
                plt.close()
                
        except Exception as e:
            print(f"生成图表时出错: {e}")
            
        return charts
        
    def generate_detailed_analysis(self) -> Dict[str, Any]:
        """生成详细分析结果"""
        analysis = {}
        
        # 眼部分析
        eye_data = self.analysis_data.get("eye", {})
        analysis["eye"] = {
            "blink_rate": eye_data.get("blink_rate", 0),
            "baseline_deviation": eye_data.get("baseline_deviation", 0),
            "gaze_stability": eye_data.get("gaze_stability", 0),
            "pupil_change": eye_data.get("pupil_change", 0),
            "is_suspicious": eye_data.get("is_suspicious", False),
            "analysis": self._analyze_eye_behavior(eye_data)
        }
        
        # 头部分析
        head_data = self.analysis_data.get("head", {})
        analysis["head"] = {
            "nod_frequency": head_data.get("nod_frequency", 0),
            "shake_frequency": head_data.get("shake_frequency", 0),
            "movement_smoothness": head_data.get("movement_smoothness", 0),
            "is_stiff": head_data.get("is_stiff", False),
            "is_suspicious": head_data.get("is_suspicious", False),
            "analysis": self._analyze_head_behavior(head_data)
        }
        
        # 嘴部分析
        mouth_data = self.analysis_data.get("mouth", {})
        analysis["mouth"] = {
            "lip_purse_frequency": mouth_data.get("lip_purse_frequency", 0),
            "corner_depress_frequency": mouth_data.get("corner_depress_frequency", 0),
            "asymmetric_smile_frequency": mouth_data.get("asymmetric_smile_frequency", 0),
            "lip_lick_frequency": mouth_data.get("lip_lick_frequency", 0),
            "is_suspicious": mouth_data.get("is_suspicious", False),
            "analysis": self._analyze_mouth_behavior(mouth_data)
        }
        
        # 身体分析
        body_data = self.analysis_data.get("body", {})
        analysis["body"] = {
            "self_touch_frequency": body_data.get("self_touch_frequency", 0),
            "barrier_pose_frequency": body_data.get("barrier_pose_frequency", 0),
            "orientation_change_frequency": body_data.get("orientation_change_frequency", 0),
            "is_stiff": body_data.get("is_stiff", False),
            "is_agitated": body_data.get("is_agitated", False),
            "is_suspicious": body_data.get("is_suspicious", False),
            "analysis": self._analyze_body_behavior(body_data)
        }
        
        # 语音分析
        voice_data = self.analysis_data.get("voice", {})
        analysis["voice"] = {
            "pitch_std": voice_data.get("pitch_std", 0),
            "speech_rate_variation": voice_data.get("speech_rate_variation", 0),
            "filler_density": voice_data.get("filler_density", 0),
            "pause_frequency": voice_data.get("pause_frequency", 0),
            "is_suspicious": voice_data.get("is_suspicious", False),
            "suspicion_factors": voice_data.get("suspicion_factors", []),
            "analysis": self._analyze_voice_behavior(voice_data)
        }
        
        return analysis
        
    def _analyze_eye_behavior(self, eye_data: Dict) -> str:
        """分析眼部行为"""
        analysis_parts = []
        
        blink_rate = eye_data.get("blink_rate", 0)
        if blink_rate > 25:
            analysis_parts.append(f"眨眼频率异常高({blink_rate:.1f}次/分钟)，可能表示紧张或焦虑")
        elif blink_rate < 10:
            analysis_parts.append(f"眨眼频率异常低({blink_rate:.1f}次/分钟)，可能表示刻意控制")
        
        baseline_deviation = eye_data.get("baseline_deviation", 0)
        if abs(baseline_deviation) > 40:
            analysis_parts.append(f"与基线偏差过大({baseline_deviation:.1f}%)，行为模式异常")
        
        gaze_stability = eye_data.get("gaze_stability", 0)
        if gaze_stability > 0.3:
            analysis_parts.append("注视不稳定，频繁视线移动")
        
        if not analysis_parts:
            analysis_parts.append("眼部行为正常，未检测到明显异常")
            
        return "；".join(analysis_parts)
        
    def _analyze_head_behavior(self, head_data: Dict) -> str:
        """分析头部行为"""
        analysis_parts = []
        
        if head_data.get("is_stiff", False):
            analysis_parts.append("头部运动异常僵硬，缺乏自然动作")
        
        movement_smoothness = head_data.get("movement_smoothness", 0)
        if movement_smoothness < 0.3:
            analysis_parts.append("头部运动不流畅，动作生硬")
        
        nod_freq = head_data.get("nod_frequency", 0)
        shake_freq = head_data.get("shake_frequency", 0)
        if nod_freq > 2.0:
            analysis_parts.append(f"点头频率过高({nod_freq:.1f}次/秒)")
        if shake_freq > 2.0:
            analysis_parts.append(f"摇头频率过高({shake_freq:.1f}次/秒)")
        
        if not analysis_parts:
            analysis_parts.append("头部运动正常，姿态自然")
            
        return "；".join(analysis_parts)
        
    def _analyze_mouth_behavior(self, mouth_data: Dict) -> str:
        """分析嘴部行为"""
        analysis_parts = []
        
        lip_purse_freq = mouth_data.get("lip_purse_frequency", 0)
        if lip_purse_freq > 10:
            analysis_parts.append(f"频繁嘴唇紧抿({lip_purse_freq:.1f}次/分钟)，可能表示紧张")
        
        corner_depress_freq = mouth_data.get("corner_depress_frequency", 0)
        if corner_depress_freq > 5:
            analysis_parts.append(f"频繁嘴角下拉({corner_depress_freq:.1f}次/分钟)，可能表示负面情绪")
        
        asymmetric_smile_freq = mouth_data.get("asymmetric_smile_frequency", 0)
        if asymmetric_smile_freq > 3:
            analysis_parts.append(f"频繁不对称笑容({asymmetric_smile_freq:.1f}次/分钟)，可能表示虚假表情")
        
        lip_lick_freq = mouth_data.get("lip_lick_frequency", 0)
        if lip_lick_freq > 8:
            analysis_parts.append(f"频繁舔唇({lip_lick_freq:.1f}次/分钟)，可能表示焦虑")
        
        if not analysis_parts:
            analysis_parts.append("嘴部表情正常，未检测到明显异常")
            
        return "；".join(analysis_parts)
        
    def _analyze_body_behavior(self, body_data: Dict) -> str:
        """分析身体行为"""
        analysis_parts = []
        
        self_touch_freq = body_data.get("self_touch_frequency", 0)
        if self_touch_freq > 10:
            analysis_parts.append(f"频繁自我触摸({self_touch_freq:.1f}次/分钟)，可能表示紧张或防御")
        
        barrier_pose_freq = body_data.get("barrier_pose_frequency", 0)
        if barrier_pose_freq > 5:
            analysis_parts.append(f"持续屏障姿势({barrier_pose_freq:.1f}次/分钟)，可能表示防御心理")
        
        orientation_change_freq = body_data.get("orientation_change_frequency", 0)
        if orientation_change_freq > 8:
            analysis_parts.append(f"频繁朝向变化({orientation_change_freq:.1f}次/分钟)，可能表示不安")
        
        if body_data.get("is_stiff", False):
            analysis_parts.append("身体姿态异常僵硬")
        
        if body_data.get("is_agitated", False):
            analysis_parts.append("身体运动异常躁动")
        
        if not analysis_parts:
            analysis_parts.append("身体姿态正常，动作自然")
            
        return "；".join(analysis_parts)
        
    def _analyze_voice_behavior(self, voice_data: Dict) -> str:
        """分析语音行为"""
        analysis_parts = []
        
        pitch_std = voice_data.get("pitch_std", 0)
        if pitch_std > 30:
            analysis_parts.append(f"音高变化异常(标准差:{pitch_std:.1f}Hz)，可能表示紧张")
        
        speech_rate_var = voice_data.get("speech_rate_variation", 0)
        if speech_rate_var > 0.3:
            analysis_parts.append(f"语速变化异常(变异系数:{speech_rate_var:.2f})，可能表示不自然")
        
        filler_density = voice_data.get("filler_density", 0)
        if filler_density > 0.15:
            analysis_parts.append(f"填充词使用频繁(密度:{filler_density:.2f})，可能表示犹豫")
        
        pause_freq = voice_data.get("pause_frequency", 0)
        if pause_freq > 10:
            analysis_parts.append(f"停顿频率异常({pause_freq:.1f}次/100词)，可能表示思考困难")
        
        suspicion_factors = voice_data.get("suspicion_factors", [])
        if suspicion_factors:
            analysis_parts.append(f"检测到可疑因素: {', '.join(suspicion_factors)}")
        
        if not analysis_parts:
            analysis_parts.append("语音特征正常，未检测到明显异常")
            
        return "；".join(analysis_parts)
        
    def generate_html_report(self) -> str:
        """生成HTML格式的报告"""
        # 生成图表
        charts = self.generate_charts()
        
        # 生成详细分析
        detailed_analysis = self.generate_detailed_analysis()
        
        # 获取基本信息
        credibility_data = self.analysis_data.get("credibility", {})
        score = credibility_data.get("score", 0)
        level = credibility_data.get("level", "未知")
        
        # 确定风险等级颜色
        if score < 30:
            risk_color = "#28a745"  # 绿色
            risk_level = "低风险"
        elif score < 70:
            risk_color = "#ffc107"  # 黄色
            risk_level = "疑似撒谎"
        else:
            risk_color = "#dc3545"  # 红色
            risk_level = "高度疑似撒谎"
        
        # HTML模板
        html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>多模态撒谎研判分析报告</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f8f9fa;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            border-bottom: 3px solid #007bff;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        .header h1 {
            color: #007bff;
            margin: 0;
            font-size: 2.5em;
        }
        .header .subtitle {
            color: #6c757d;
            margin: 10px 0;
            font-size: 1.2em;
        }
        .summary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        .summary h2 {
            margin-top: 0;
            font-size: 1.8em;
        }
        .score-display {
            text-align: center;
            margin: 20px 0;
        }
        .score-value {
            font-size: 4em;
            font-weight: bold;
            color: {{ risk_color }};
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .risk-level {
            font-size: 1.5em;
            margin-top: 10px;
            font-weight: bold;
        }
        .section {
            margin-bottom: 30px;
            padding: 20px;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            background: #f8f9fa;
        }
        .section h3 {
            color: #495057;
            border-bottom: 2px solid #007bff;
            padding-bottom: 10px;
            margin-bottom: 15px;
        }
        .metric {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #e9ecef;
        }
        .metric:last-child {
            border-bottom: none;
        }
        .metric-label {
            font-weight: bold;
            color: #495057;
        }
        .metric-value {
            color: #6c757d;
        }
        .analysis-text {
            background: white;
            padding: 15px;
            border-left: 4px solid #007bff;
            margin-top: 15px;
            border-radius: 0 5px 5px 0;
        }
        .chart-container {
            text-align: center;
            margin: 20px 0;
        }
        .chart-container img {
            max-width: 100%;
            height: auto;
            border: 1px solid #dee2e6;
            border-radius: 5px;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #dee2e6;
            color: #6c757d;
        }
        .warning {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .timestamp {
            color: #6c757d;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>多模态撒谎研判分析报告</h1>
            <div class="subtitle">基于人工智能的多模态生理与行为特征分析</div>
            <div class="timestamp">报告生成时间: {{ report_time }}</div>
            <div class="timestamp">分析会话时长: {{ session_duration }}</div>
        </div>
        
        <div class="summary">
            <h2>分析摘要</h2>
            <div class="score-display">
                <div class="score-value">{{ score }}</div>
                <div class="risk-level">{{ risk_level }}</div>
            </div>
            <p style="text-align: center; font-size: 1.1em; margin-top: 20px;">
                综合可信度评分: {{ score }}/100 | 风险等级: {{ level }}
            </p>
        </div>
        
        <div class="warning">
            <strong>重要声明：</strong>本系统基于多项学术研究开发，仅供辅助参考使用。根据 Bond & DePaulo (2006) 的研究，人类测谎的准确率仅略高于随机猜测（约54%）。本系统不应作为唯一或绝对的判断依据，请结合其他证据进行综合判断。
        </div>
        
        {% if charts.credibility_trend %}
        <div class="section">
            <h3>可信度评分趋势</h3>
            <div class="chart-container">
                <img src="data:image/png;base64,{{ charts.credibility_trend }}" alt="可信度评分趋势图">
            </div>
        </div>
        {% endif %}
        
        {% if charts.contributions %}
        <div class="section">
            <h3>各模块风险贡献度</h3>
            <div class="chart-container">
                <img src="data:image/png;base64,{{ charts.contributions }}" alt="各模块贡献度图">
            </div>
        </div>
        {% endif %}
        
        <div class="section">
            <h3>眼部行为分析</h3>
            <div class="metric">
                <span class="metric-label">眨眼频率</span>
                <span class="metric-value">{{ detailed_analysis.eye.blink_rate:.1f }} 次/分钟</span>
            </div>
            <div class="metric">
                <span class="metric-label">基线偏差</span>
                <span class="metric-value">{{ detailed_analysis.eye.baseline_deviation:.1f }}%</span>
            </div>
            <div class="metric">
                <span class="metric-label">注视稳定性</span>
                <span class="metric-value">{{ detailed_analysis.eye.gaze_stability:.3f }}</span>
            </div>
            <div class="metric">
                <span class="metric-label">瞳孔变化</span>
                <span class="metric-value">{{ detailed_analysis.eye.pupil_change:.3f }}</span>
            </div>
            <div class="metric">
                <span class="metric-label">可疑状态</span>
                <span class="metric-value" style="color: {{ 'red' if detailed_analysis.eye.is_suspicious else 'green' }}">
                    {{ '是' if detailed_analysis.eye.is_suspicious else '否' }}
                </span>
            </div>
            <div class="analysis-text">
                <strong>分析结果：</strong>{{ detailed_analysis.eye.analysis }}
            </div>
        </div>
        
        <div class="section">
            <h3>头部运动分析</h3>
            <div class="metric">
                <span class="metric-label">点头频率</span>
                <span class="metric-value">{{ detailed_analysis.head.nod_frequency:.1f }} 次/秒</span>
            </div>
            <div class="metric">
                <span class="metric-label">摇头频率</span>
                <span class="metric-value">{{ detailed_analysis.head.shake_frequency:.1f }} 次/秒</span>
            </div>
            <div class="metric">
                <span class="metric-label">运动流畅度</span>
                <span class="metric-value">{{ detailed_analysis.head.movement_smoothness:.3f }}</span>
            </div>
            <div class="metric">
                <span class="metric-label">异常僵硬</span>
                <span class="metric-value" style="color: {{ 'red' if detailed_analysis.head.is_stiff else 'green' }}">
                    {{ '是' if detailed_analysis.head.is_stiff else '否' }}
                </span>
            </div>
            <div class="metric">
                <span class="metric-label">可疑状态</span>
                <span class="metric-value" style="color: {{ 'red' if detailed_analysis.head.is_suspicious else 'green' }}">
                    {{ '是' if detailed_analysis.head.is_suspicious else '否' }}
                </span>
            </div>
            <div class="analysis-text">
                <strong>分析结果：</strong>{{ detailed_analysis.head.analysis }}
            </div>
        </div>
        
        <div class="section">
            <h3>嘴部表情分析</h3>
            <div class="metric">
                <span class="metric-label">嘴唇紧抿频率</span>
                <span class="metric-value">{{ detailed_analysis.mouth.lip_purse_frequency:.1f }} 次/分钟</span>
            </div>
            <div class="metric">
                <span class="metric-label">嘴角下拉频率</span>
                <span class="metric-value">{{ detailed_analysis.mouth.corner_depress_frequency:.1f }} 次/分钟</span>
            </div>
            <div class="metric">
                <span class="metric-label">不对称笑容频率</span>
                <span class="metric-value">{{ detailed_analysis.mouth.asymmetric_smile_frequency:.1f }} 次/分钟</span>
            </div>
            <div class="metric">
                <span class="metric-label">舔唇频率</span>
                <span class="metric-value">{{ detailed_analysis.mouth.lip_lick_frequency:.1f }} 次/分钟</span>
            </div>
            <div class="metric">
                <span class="metric-label">可疑状态</span>
                <span class="metric-value" style="color: {{ 'red' if detailed_analysis.mouth.is_suspicious else 'green' }}">
                    {{ '是' if detailed_analysis.mouth.is_suspicious else '否' }}
                </span>
            </div>
            <div class="analysis-text">
                <strong>分析结果：</strong>{{ detailed_analysis.mouth.analysis }}
            </div>
        </div>
        
        <div class="section">
            <h3>肢体语言分析</h3>
            <div class="metric">
                <span class="metric-label">自我触摸频率</span>
                <span class="metric-value">{{ detailed_analysis.body.self_touch_frequency:.1f }} 次/分钟</span>
            </div>
            <div class="metric">
                <span class="metric-label">屏障姿势频率</span>
                <span class="metric-value">{{ detailed_analysis.body.barrier_pose_frequency:.1f }} 次/分钟</span>
            </div>
            <div class="metric">
                <span class="metric-label">朝向变化频率</span>
                <span class="metric-value">{{ detailed_analysis.body.orientation_change_frequency:.1f }} 次/分钟</span>
            </div>
            <div class="metric">
                <span class="metric-label">异常僵硬</span>
                <span class="metric-value" style="color: {{ 'red' if detailed_analysis.body.is_stiff else 'green' }}">
                    {{ '是' if detailed_analysis.body.is_stiff else '否' }}
                </span>
            </div>
            <div class="metric">
                <span class="metric-label">异常躁动</span>
                <span class="metric-value" style="color: {{ 'red' if detailed_analysis.body.is_agitated else 'green' }}">
                    {{ '是' if detailed_analysis.body.is_agitated else '否' }}
                </span>
            </div>
            <div class="metric">
                <span class="metric-label">可疑状态</span>
                <span class="metric-value" style="color: {{ 'red' if detailed_analysis.body.is_suspicious else 'green' }}">
                    {{ '是' if detailed_analysis.body.is_suspicious else '否' }}
                </span>
            </div>
            <div class="analysis-text">
                <strong>分析结果：</strong>{{ detailed_analysis.body.analysis }}
            </div>
        </div>
        
        <div class="section">
            <h3>语音特征分析</h3>
            <div class="metric">
                <span class="metric-label">音高标准差</span>
                <span class="metric-value">{{ detailed_analysis.voice.pitch_std:.1f }} Hz</span>
            </div>
            <div class="metric">
                <span class="metric-label">语速变化系数</span>
                <span class="metric-value">{{ detailed_analysis.voice.speech_rate_variation:.3f }}</span>
            </div>
            <div class="metric">
                <span class="metric-label">填充词密度</span>
                <span class="metric-value">{{ detailed_analysis.voice.filler_density:.3f }}</span>
            </div>
            <div class="metric">
                <span class="metric-label">停顿频率</span>
                <span class="metric-value">{{ detailed_analysis.voice.pause_frequency:.1f }} 次/100词</span>
            </div>
            <div class="metric">
                <span class="metric-label">可疑状态</span>
                <span class="metric-value" style="color: {{ 'red' if detailed_analysis.voice.is_suspicious else 'green' }}">
                    {{ '是' if detailed_analysis.voice.is_suspicious else '否' }}
                </span>
            </div>
            {% if detailed_analysis.voice.suspicion_factors %}
            <div class="metric">
                <span class="metric-label">可疑因素</span>
                <span class="metric-value">{{ ', '.join(detailed_analysis.voice.suspicion_factors) }}</span>
            </div>
            {% endif %}
            <div class="analysis-text">
                <strong>分析结果：</strong>{{ detailed_analysis.voice.analysis }}
            </div>
        </div>
        
        {% if charts.eye_analysis %}
        <div class="section">
            <h3>眼部行为详细图表</h3>
            <div class="chart-container">
                <img src="data:image/png;base64,{{ charts.eye_analysis }}" alt="眼部行为分析图">
            </div>
        </div>
        {% endif %}
        
        <div class="footer">
            <p><strong>学术依据：</strong></p>
            <p>1. Ekman, P. & Friesen, W. V. (1978). Facial Action Coding System (FACS)</p>
            <p>2. Porter, S. & Ten Brinke, L. (2008). Reading between the lies</p>
            <p>3. Vrij, A. (2008). Detecting lies and deceit: Pitfalls and opportunities</p>
            <p>4. DePaulo, B. M., et al. (2003). Cues to deception</p>
            <p>5. Bond, C. F., & DePaulo, B. M. (2006). Accuracy of deception judgments</p>
            <br>
            <p><strong>报告ID：</strong>{{ report_id }}</p>
            <p><strong>生成时间：</strong>{{ report_time }}</p>
        </div>
    </div>
</body>
</html>
        """
        
        # 渲染模板
        template = Template(html_template)
        html_content = template.render(
            report_time=datetime.now().strftime("%Y年%m月%d日 %H:%M:%S"),
            session_duration=self.get_session_duration(),
            score=score,
            level=level,
            risk_color=risk_color,
            risk_level=risk_level,
            charts=charts,
            detailed_analysis=detailed_analysis,
            report_id=self.report_id
        )
        
        return html_content
        
    def save_report(self, filename: str = None) -> str:
        """保存报告到文件"""
        if filename is None:
            filename = f"analysis_report_{self.report_id}.html"
        
        html_content = self.generate_html_report()
        
        # 确保reports目录存在
        os.makedirs("reports", exist_ok=True)
        
        filepath = os.path.join("reports", filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        return filepath
        
    def get_report_data(self) -> Dict:
        """获取报告数据（用于API返回）"""
        return {
            "report_id": self.report_id,
            "session_duration": self.get_session_duration(),
            "analysis_data": self.analysis_data,
            "detailed_analysis": self.generate_detailed_analysis(),
            "charts": self.generate_charts()
        }
