import numpy as np
import time

class CredibilityAssessment:
    def __init__(self):
        # 各模块权重
        self.weights = {
            "eye": 0.25,  # 25%
            "head": 0.15,  # 15%
            "mouth": 0.20,  # 20%
            "body": 0.15,  # 15%
            "voice": 0.25   # 25%
        }
        
        # 风险等级阈值
        self.RISK_THRESHOLDS = {
            "low": 30,      # 0-30: 低风险
            "medium": 70    # 31-70: 中等风险, 71-100: 高风险
        }
        
        # 上次评估时间
        self.last_assessment_time = time.time()
        
        # 评分历史
        self.score_history = []
        self.max_history_length = 100
    
    def assess_eye_credibility(self, eye_data):
        """评估眼部可信度"""
        if not eye_data:
            return 0
        
        score = 0
        
        # 眨眼频率异常
        if "baseline_deviation" in eye_data:
            deviation = abs(eye_data["baseline_deviation"])
            if deviation > 40:
                score += 30
            elif deviation > 20:
                score += 15
        
        # 注视不稳定
        if "gaze_stability" in eye_data:
            stability = eye_data["gaze_stability"]
            if stability > 0.3:
                score += 25
            elif stability > 0.15:
                score += 10
        
        # 瞳孔变化异常
        if "pupil_change" in eye_data:
            pupil_change = eye_data["pupil_change"]
            if pupil_change > 0.2:
                score += 20
            elif pupil_change > 0.1:
                score += 10
        
        # 视线偏离频繁
        if "gaze_deviation_freq" in eye_data:
            deviation_freq = eye_data["gaze_deviation_freq"]
            if deviation_freq > 0.5:
                score += 25
            elif deviation_freq > 0.3:
                score += 15
        
        # 直接使用模块的可疑性判断
        if "is_suspicious" in eye_data and eye_data["is_suspicious"]:
            score = max(score, 50)  # 确保至少达到中等风险
        
        return min(100, score)
    
    def assess_head_credibility(self, head_data):
        """评估头部可信度"""
        if not head_data:
            return 0
        
        score = 0
        
        # 头部僵硬
        if "is_stiff" in head_data and head_data["is_stiff"]:
            score += 40
        
        # 运动不流畅
        if "movement_smoothness" in head_data:
            smoothness = head_data["movement_smoothness"]
            if smoothness < 0.3:
                score += 30
            elif smoothness < 0.6:
                score += 15
        
        # 频繁点头或摇头
        if "nod_frequency" in head_data and "shake_frequency" in head_data:
            nod_freq = head_data["nod_frequency"]
            shake_freq = head_data["shake_frequency"]
            
            if nod_freq > 2.0 or shake_freq > 2.0:
                score += 35
            elif nod_freq > 1.0 or shake_freq > 1.0:
                score += 20
        
        # 头部运动幅度异常
        if "x_amplitude" in head_data and "y_amplitude" in head_data:
            x_amp = head_data["x_amplitude"]
            y_amp = head_data["y_amplitude"]
            
            if x_amp > 0.3 or y_amp > 0.3:
                score += 25  # 幅度过大
            elif x_amp < 0.01 and y_amp < 0.01:
                score += 20  # 幅度过小
        
        # 直接使用模块的可疑性判断
        if "is_suspicious" in head_data and head_data["is_suspicious"]:
            score = max(score, 50)  # 确保至少达到中等风险
        
        return min(100, score)
    
    def assess_mouth_credibility(self, mouth_data):
        """评估嘴部可信度"""
        if not mouth_data:
            return 0
        
        score = 0
        
        # 频繁嘴唇紧抿
        if "lip_purse_frequency" in mouth_data:
            lip_purse_freq = mouth_data["lip_purse_frequency"]
            if lip_purse_freq > 10:
                score += 30
            elif lip_purse_freq > 5:
                score += 15
        
        # 频繁嘴角下拉
        if "corner_depress_frequency" in mouth_data:
            corner_depress_freq = mouth_data["corner_depress_frequency"]
            if corner_depress_freq > 5:
                score += 25
            elif corner_depress_freq > 2:
                score += 10
        
        # 不对称笑容
        if "asymmetric_smile_frequency" in mouth_data and "asymmetry_values" in mouth_data:
            asymmetric_smile_freq = mouth_data["asymmetric_smile_frequency"]
            asymmetry_values = mouth_data["asymmetry_values"]
            
            max_asymmetry = max(asymmetry_values) if asymmetry_values else 0
            
            if asymmetric_smile_freq > 3 and max_asymmetry > 0.3:
                score += 35
            elif asymmetric_smile_freq > 1 and max_asymmetry > 0.2:
                score += 20
        
        # 频繁舔唇
        if "lip_lick_frequency" in mouth_data:
            lip_lick_freq = mouth_data["lip_lick_frequency"]
            if lip_lick_freq > 8:
                score += 30
            elif lip_lick_freq > 4:
                score += 15
        
        # 直接使用模块的可疑性判断
        if "is_suspicious" in mouth_data and mouth_data["is_suspicious"]:
            score = max(score, 50)  # 确保至少达到中等风险
        
        return min(100, score)
    
    def assess_body_credibility(self, body_data):
        """评估肢体语言可信度"""
        if not body_data:
            return 0
        
        score = 0
        
        # 频繁自我触摸
        if "self_touch_frequency" in body_data:
            self_touch_freq = body_data["self_touch_frequency"]
            if self_touch_freq > 10:
                score += 35
            elif self_touch_freq > 5:
                score += 20
        
        # 持续屏障姿势
        if "barrier_pose_frequency" in body_data:
            barrier_pose_freq = body_data["barrier_pose_frequency"]
            if barrier_pose_freq > 5:
                score += 30
            elif barrier_pose_freq > 2:
                score += 15
        
        # 频繁朝向变化
        if "orientation_change_frequency" in body_data:
            orientation_change_freq = body_data["orientation_change_frequency"]
            if orientation_change_freq > 8:
                score += 25
            elif orientation_change_freq > 4:
                score += 15
        
        # 异常僵硬或躁动
        if "is_stiff" in body_data and body_data["is_stiff"]:
            score += 30
        
        if "is_agitated" in body_data and body_data["is_agitated"]:
            score += 25
        
        # 直接使用模块的可疑性判断
        if "is_suspicious" in body_data and body_data["is_suspicious"]:
            score = max(score, 50)  # 确保至少达到中等风险
        
        return min(100, score)
    
    def assess_voice_credibility(self, voice_data):
        """评估语音可信度"""
        if not voice_data:
            return 0
        
        score = 0
        
        # 音高变化异常
        if "pitch_std" in voice_data:
            pitch_std = voice_data["pitch_std"]
            if pitch_std > 30:
                score += 30
            elif pitch_std > 20:
                score += 15
        
        # 语速变化异常
        if "speech_rate_variation" in voice_data:
            speech_rate_var = voice_data["speech_rate_variation"]
            if speech_rate_var > 0.3:
                score += 25
            elif speech_rate_var > 0.2:
                score += 15
        
        # 填充词密度高
        if "filler_density" in voice_data:
            filler_density = voice_data["filler_density"]
            if filler_density > 0.15:
                score += 30
            elif filler_density > 0.1:
                score += 15
        
        # 停顿频率高
        if "pause_frequency" in voice_data:
            pause_freq = voice_data["pause_frequency"]
            if pause_freq > 10:
                score += 25
            elif pause_freq > 5:
                score += 10
        
        # 直接使用模块的可疑性判断
        if "is_suspicious" in voice_data and voice_data["is_suspicious"]:
            score = max(score, 50)  # 确保至少达到中等风险
            
        # 考虑模块提供的具体可疑因素
        if "suspicion_factors" in voice_data and voice_data["suspicion_factors"]:
            # 每个可疑因素增加额外分数
            score += len(voice_data["suspicion_factors"]) * 10
        
        return min(100, score)
    
    def determine_risk_level(self, score):
        """确定风险等级"""
        if score <= self.RISK_THRESHOLDS["low"]:
            return "低风险"
        elif score <= self.RISK_THRESHOLDS["medium"]:
            return "疑似撒谎"
        else:
            return "高度疑似撒谎"
    
    def assess(self, eye_data, head_data, mouth_data, body_data, voice_data):
        """综合评估可信度"""
        # 各模块评分
        eye_score = self.assess_eye_credibility(eye_data)
        head_score = self.assess_head_credibility(head_data)
        mouth_score = self.assess_mouth_credibility(mouth_data)
        body_score = self.assess_body_credibility(body_data)
        voice_score = self.assess_voice_credibility(voice_data)
        
        # 加权综合评分
        total_score = (
            eye_score * self.weights["eye"] +
            head_score * self.weights["head"] +
            mouth_score * self.weights["mouth"] +
            body_score * self.weights["body"] +
            voice_score * self.weights["voice"]
        )
        
        # 四舍五入到整数
        total_score = round(total_score)
        
        # 确定风险等级
        risk_level = self.determine_risk_level(total_score)
        
        # 计算各模块贡献
        contributions = {
            "eye": (eye_score * self.weights["eye"]) / total_score if total_score > 0 else self.weights["eye"],
            "head": (head_score * self.weights["head"]) / total_score if total_score > 0 else self.weights["head"],
            "mouth": (mouth_score * self.weights["mouth"]) / total_score if total_score > 0 else self.weights["mouth"],
            "body": (body_score * self.weights["body"]) / total_score if total_score > 0 else self.weights["body"],
            "voice": (voice_score * self.weights["voice"]) / total_score if total_score > 0 else self.weights["voice"]
        }
        
        # 更新评分历史
        self.score_history.append(total_score)
        if len(self.score_history) > self.max_history_length:
            self.score_history.pop(0)
        
        # 更新评估时间
        self.last_assessment_time = time.time()
        
        return {
            "score": total_score,
            "level": risk_level,
            "contributions": {
                "eye": float(contributions["eye"]),
                "head": float(contributions["head"]),
                "mouth": float(contributions["mouth"]),
                "body": float(contributions["body"]),
                "voice": float(contributions["voice"])
            },
            "module_scores": {
                "eye": float(eye_score),
                "head": float(head_score),
                "mouth": float(mouth_score),
                "body": float(body_score),
                "voice": float(voice_score)
            },
            "score_history": [float(score) for score in self.score_history]
        }
