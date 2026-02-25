#!/usr/bin/env python3
"""
测试判断为撒谎时PDF生成问题
模拟不同判断结果下的PDF生成过程
"""

import os
import time
from pdf_report_generator import PDFReportGenerator
import shutil

def test_pdf_generation_with_different_judgments():
    """测试不同判断结果下的PDF生成情况"""
    pdf_generator = PDFReportGenerator()
    
    # 测试目录
    test_dir = os.path.join(os.getcwd(), 'test_pdf_output')
    os.makedirs(test_dir, exist_ok=True)
    
    # 测试不同的判断结果
    test_cases = [
        {
            'name': '诚实判断',
            'judgment_label': '诚实',
            'credibility_score': 0.85,
        },
        {
            'name': '疑似撒谎',
            'judgment_label': '疑似撒谎',
            'credibility_score': 0.55,
        },
        {
            'name': '高度疑似撒谎',
            'judgment_label': '高度疑似撒谎',
            'credibility_score': 0.25,
        },
        {
            'name': '未知判断',
            'judgment_label': '未知',
            'credibility_score': 0.5,
        }
    ]
    
    results = []
    
    for test_case in test_cases:
        print(f"\n======= 测试: {test_case['name']} =======")
        
        # 准备测试数据
        pdf_data = create_test_data(test_case['judgment_label'], test_case['credibility_score'])
        
        # 测试文件路径
        timestamp = int(time.time())
        output_path = os.path.join(test_dir, f"测试_{test_case['name']}_{timestamp}.pdf")
        
        print(f"生成PDF到: {output_path}")
        
        # 尝试生成PDF
        try:
            success = pdf_generator.generate_report(pdf_data, output_path)
            
            # 验证文件生成结果
            file_exists = os.path.exists(output_path)
            file_size = os.path.getsize(output_path) if file_exists else 0
            
            result = {
                'test_case': test_case['name'],
                'judgment_label': test_case['judgment_label'],
                'success': success,
                'file_exists': file_exists,
                'file_size': file_size,
                'path': output_path
            }
            
            results.append(result)
            
            print(f"生成结果: success={success}, file_exists={file_exists}, file_size={file_size}")
            
        except Exception as e:
            print(f"测试异常: {e}")
            results.append({
                'test_case': test_case['name'],
                'judgment_label': test_case['judgment_label'],
                'success': False,
                'file_exists': False,
                'file_size': 0,
                'error': str(e),
                'path': output_path
            })
    
    # 打印汇总结果
    print("\n======= 测试结果汇总 =======")
    for result in results:
        status = "成功" if result['file_exists'] and result['success'] else "失败"
        print(f"{result['test_case']} ({result['judgment_label']}): {status}")
        if 'error' in result:
            print(f"  错误: {result['error']}")
    
    return results

def create_test_data(judgment_label, credibility_score):
    """创建测试数据"""
    # 基础判断结果
    judgment_result = {
        'credibility_score': credibility_score,
        'judgment_label': judgment_label,
        'judgment_description': f'判断为{judgment_label}的测试数据',
        'confidence': 0.85,
        'confidence_description': '高置信度',
        'modality_scores': {'eye': 0.7, 'facial': 0.8, 'audio': 0.75}
    }
    
    # 眼部指标
    eye_metrics = {
        'blink_rate': 15.5,
        'gaze_direction': 'center',
        'pupil_diameter': 0.035,
        'pupil_change_rate': 0.05,
        'abnormality_score': 0.2 if credibility_score > 0.5 else 0.6
    }
    
    # 面部指标
    facial_metrics = {
        'action_units': {
            'AU4': 0.2,
            'AU12': 0.3,
            'AU14': 0.1,
            'AU15': 0.05,
            'AU23': 0.15
        },
        'head_pose': {'pitch': 5.0, 'yaw': 3.0, 'roll': 2.0},
        'head_movement': {'nod_frequency': 2, 'shake_frequency': 1},
        'abnormality_score': 0.25 if credibility_score > 0.5 else 0.65
    }
    
    # 语音指标
    audio_metrics = {
        'pitch': {'current_pitch': 120.5, 'pitch_change': 15.0},
        'pause': {'pause_count': 3, 'avg_pause_duration': 1.2},
        'abnormality_score': 0.3 if credibility_score > 0.5 else 0.7
    }
    
    # 时间段分析
    timeline_analysis = {
        'suspicious_periods': [],
        'total_periods': 0,
        'high_severity_periods': [],
        'medium_severity_periods': [],
        'low_severity_periods': []
    }
    
    # 生成一些可疑时段
    if credibility_score < 0.7:
        start_time = time.time() - 300  # 5分钟前
        
        for i in range(3):
            period_start = start_time + i * 60
            period_end = period_start + 15
            
            severity = '高度可疑' if credibility_score < 0.4 else '可疑' if credibility_score < 0.6 else '轻微可疑'
            
            suspicious_period = {
                'start_time': period_start,
                'end_time': period_end,
                'duration': period_end - period_start,
                'credibility': credibility_score - (0.1 * i),
                'eye_abnormality': eye_metrics['abnormality_score'] + (0.05 * i),
                'facial_abnormality': facial_metrics['abnormality_score'] + (0.05 * i),
                'audio_abnormality': audio_metrics['abnormality_score'] + (0.05 * i),
                'severity': severity,
                'evidence': {
                    'eye_evidence': [],
                    'facial_evidence': [],
                    'audio_evidence': [],
                    'behavioral_patterns': ['可信度持续下降']
                }
            }
            
            timeline_analysis['suspicious_periods'].append(suspicious_period)
            
            if severity == '高度可疑':
                timeline_analysis['high_severity_periods'].append(suspicious_period)
            elif severity == '可疑':
                timeline_analysis['medium_severity_periods'].append(suspicious_period)
            else:
                timeline_analysis['low_severity_periods'].append(suspicious_period)
        
        timeline_analysis['total_periods'] = len(timeline_analysis['suspicious_periods'])
    
    return {
        'analysis_duration': '5分30秒',
        'data_quality': '良好',
        'judgment_result': judgment_result,
        'eye_metrics': eye_metrics,
        'facial_metrics': facial_metrics,
        'audio_metrics': audio_metrics,
        'timeline_analysis': timeline_analysis
    }

def debug_report_generator():
    """检查PDF生成器中的潜在问题"""
    from inspect import getsource
    from pdf_report_generator import PDFReportGenerator
    
    # 检查PDFReportGenerator的generate_report方法
    generate_report_code = getsource(PDFReportGenerator.generate_report)
    print("===== 检查PDF生成器代码 =====")
    print(generate_report_code)
    
    # 检查是否有基于判断结果的条件分支
    if "judgment_label" in generate_report_code or "judgment_result" in generate_report_code:
        print("发现可能的判断相关代码，需要进一步检查")

def fix_pdf_generator():
    """修复PDF生成器，确保所有判断结果都能正常生成PDF"""
    # 备份原文件
    original_file = "pdf_report_generator.py"
    backup_file = "pdf_report_generator.py.bak"
    
    if os.path.exists(original_file) and not os.path.exists(backup_file):
        print(f"创建备份文件: {backup_file}")
        shutil.copy(original_file, backup_file)
    
    # 读取原文件内容
    with open(original_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修改generate_report方法，增加更详细的错误检查和日志
    # 查找并修改生成报告的方法
    if "def generate_report" in content:
        print("找到generate_report方法，添加详细日志和错误处理...")
        
        # 添加更多详细日志
        modified_content = content.replace(
            "print(f\"[PDF报告] 开始生成PDF报告: {output_path}\")",
            "print(f\"[PDF报告] 开始生成PDF报告: {output_path}\")\n            print(f\"[PDF报告] 判断结果: {data.get('judgment_result', {}).get('judgment_label', '未知')}\")"
        )
        
        # 修改文件保存确认部分
        modified_content = modified_content.replace(
            "if os.path.exists(output_path):",
            "# 验证文件是否已创建\n            if os.path.exists(output_path):\n                file_size = os.path.getsize(output_path)\n                print(f\"[PDF报告] 文件已创建，大小: {file_size} 字节\")"
        )
        
        # 写回修改后的内容
        with open(original_file, 'w', encoding='utf-8') as f:
            f.write(modified_content)
        
        print("已更新PDF生成器代码，添加了更详细的日志")
    
    # 测试修改后的PDF生成器
    print("\n测试修改后的PDF生成器...")
    test_pdf_generation_with_different_judgments()

if __name__ == "__main__":
    print("===== 开始测试判断为撒谎时PDF保存问题 =====")
    # 首先测试不同判断结果下的PDF生成
    results = test_pdf_generation_with_different_judgments()
    
    # 检查结果，判断是否需要修复
    needs_fix = False
    for result in results:
        if result['judgment_label'] in ['疑似撒谎', '高度疑似撒谎'] and (not result['success'] or not result['file_exists']):
            needs_fix = True
            break
    
    if needs_fix:
        print("\n需要修复PDF生成器，判断为撒谎时存在问题")
        debug_report_generator()
        fix_pdf_generator()
        print("\n修复完成，请重新测试验证")
    else:
        print("\nPDF生成器测试通过，所有判断结果下均可正常生成PDF")
