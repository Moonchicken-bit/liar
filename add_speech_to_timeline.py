"""
将语音内容添加到时间段分析
这个脚本会在GUI生成报告时被调用
"""

def add_speech_content_to_timeline(timeline_analysis, sentences):
    """
    将语音内容添加到时间段分析中
    
    Args:
        timeline_analysis: 时间段分析列表
        sentences: 逐句分析列表
        
    Returns:
        增强后的时间段分析列表
    """
    if not timeline_analysis or not sentences:
        return timeline_analysis
    
    enhanced_timeline = []
    
    for period in timeline_analysis:
        # 复制时间段数据
        enhanced_period = period.copy()
        
        # 获取时间段的开始和结束时间
        start_time = period.get('start_time', period.get('timestamp', 0))
        end_time = start_time + period.get('duration', 5)
        
        # 查找该时间段内的语音内容
        period_sentences = []
        for sentence in sentences:
            s_start = sentence.get('start_time', 0)
            s_end = sentence.get('end_time', 0)
            
            # 判断句子是否在时间段内
            if (s_start >= start_time and s_start <= end_time) or \
               (s_end >= start_time and s_end <= end_time) or \
               (s_start <= start_time and s_end >= end_time):
                period_sentences.append(sentence)
        
        # 如果找到语音内容，添加到时间段数据中
        if period_sentences:
            # 合并所有句子的内容
            all_content = []
            all_emotions = []
            
            for sent in period_sentences:
                content = sent.get('content', '[语句]')
                emotion = sent.get('emotion', '未知')
                
                all_content.append(content)
                all_emotions.append(emotion)
            
            # 添加到时间段数据
            enhanced_period['speech_content'] = '；'.join(all_content)
            enhanced_period['speech_emotion'] = '、'.join(set(all_emotions))  # 去重
            
            print(f"[时间段增强] {start_time:.1f}s: 添加语音内容 \"{enhanced_period['speech_content'][:50]}...\"")
            print(f"[时间段增强] 情绪: {enhanced_period['speech_emotion']}")
        else:
            enhanced_period['speech_content'] = ''
            enhanced_period['speech_emotion'] = ''
            print(f"[时间段增强] {start_time:.1f}s: 该时间段无语音内容")
        
        enhanced_timeline.append(enhanced_period)
    
    return enhanced_timeline


# 测试代码
if __name__ == '__main__':
    # 模拟时间段数据
    timeline = [
        {
            'start_time': 10.0,
            'timestamp': 10.0,
            'duration': 5,
            'credibility': 0.45,
            'eye_abnormality': 0.6,
            'facial_abnormality': 0.7,
            'audio_abnormality': 0.5
        },
        {
            'start_time': 20.0,
            'timestamp': 20.0,
            'duration': 5,
            'credibility': 0.38,
            'eye_abnormality': 0.8,
            'facial_abnormality': 0.6,
            'audio_abnormality': 0.7
        }
    ]
    
    # 模拟句子数据
    sentences = [
        {
            'start_time': 10.5,
            'end_time': 12.0,
            'content': '我昨天晚上在家里',
            'emotion': '平静'
        },
        {
            'start_time': 12.5,
            'end_time': 14.5,
            'content': '没有出去见任何人',
            'emotion': '紧张'
        },
        {
            'start_time': 21.0,
            'end_time': 23.0,
            'content': '我一直在看电视',
            'emotion': '焦虑'
        }
    ]
    
    # 测试
    enhanced = add_speech_content_to_timeline(timeline, sentences)
    
    print("\n增强后的时间段：")
    for i, period in enumerate(enhanced, 1):
        print(f"\n时间段 {i}:")
        print(f"  时间: {period['start_time']:.1f}s")
        print(f"  语音内容: {period.get('speech_content', '无')}")
        print(f"  情绪: {period.get('speech_emotion', '无')}")
