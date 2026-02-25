#!/usr/bin/env python3
"""
诊断保存问题
检查文件保存权限和路径问题
"""

import sys
import os
import time
import tempfile
import shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_file_save_permissions():
    """测试文件保存权限"""
    print("🔍 测试文件保存权限...")
    
    test_locations = [
        os.path.expanduser("~/Desktop"),  # 桌面
        os.path.expanduser("~/Documents"),  # 文档
        os.path.expanduser("~/Downloads"),  # 下载
        os.getcwd(),  # 当前目录
        tempfile.gettempdir(),  # 临时目录
        "D:/",  # D盘根目录
        "C:/temp"  # C盘临时目录
    ]
    
    results = {}
    
    for location in test_locations:
        try:
            if not os.path.exists(location):
                print(f"   ❌ 路径不存在: {location}")
                results[location] = False
                continue
            
            # 测试写入权限
            test_file = os.path.join(location, f"test_write_{int(time.time())}.txt")
            
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write("测试文件写入权限")
            
            # 检查文件是否真的被创建
            if os.path.exists(test_file):
                print(f"   ✅ 可以写入: {location}")
                results[location] = True
                # 清理测试文件
                try:
                    os.remove(test_file)
                except:
                    pass
            else:
                print(f"   ❌ 无法写入: {location}")
                results[location] = False
                
        except Exception as e:
            print(f"   ❌ 写入失败: {location} - {e}")
            results[location] = False
    
    return results

def test_pdf_generation_direct():
    """直接测试PDF生成"""
    print("\n📄 直接测试PDF生成...")
    
    try:
        from pdf_report_generator import PDFReportGenerator
        
        # 创建PDF生成器
        pdf_generator = PDFReportGenerator()
        
        # 创建测试数据
        test_data = {
            'analysis_duration': '30秒',
            'data_quality': '良好',
            'judgment_result': {
                'credibility_score': 0.75,
                'judgment_label': '诚实',
                'confidence': 0.85,
                'judgment_description': '未检测到明显的撒谎迹象',
                'modality_scores': {'eye': 0.8, 'facial': 0.7, 'audio': 0.9}
            },
            'eye_metrics': {
                'blink_rate': 20.0,
                'gaze_direction': 'center',
                'pupil_diameter': 0.035,
                'pupil_change_rate': 0.05,
                'abnormality_score': 0.2
            },
            'facial_metrics': {
                'action_units': {'AU4': 0.1, 'AU12': 0.3, 'AU14': 0.2, 'AU15': 0.1, 'AU23': 0.15},
                'head_pose': {'pitch': 0.5, 'yaw': 0.2, 'roll': -0.1},
                'head_movement': {'nod_frequency': 2, 'shake_frequency': 1},
                'abnormality_score': 0.15
            },
            'audio_metrics': {
                'pitch': {'current_pitch': 180.5, 'pitch_change': 5.2},
                'pause': {'pause_count': 3, 'avg_pause_duration': 1.2},
                'abnormality_score': 0.1
            },
            'timeline_analysis': {
                'suspicious_periods': [],
                'total_periods': 0,
                'high_severity_periods': [],
                'medium_severity_periods': [],
                'low_severity_periods': []
            }
        }
        
        # 测试不同位置的PDF生成
        test_locations = [
            os.path.expanduser("~/Desktop"),
            os.path.expanduser("~/Documents"),
            os.getcwd(),
            tempfile.gettempdir()
        ]
        
        for location in test_locations:
            if not os.path.exists(location):
                continue
                
            try:
                output_path = os.path.join(location, f"测试PDF_{int(time.time())}.pdf")
                print(f"   测试位置: {output_path}")
                
                success = pdf_generator.generate_report(test_data, output_path)
                
                if success and os.path.exists(output_path):
                    file_size = os.path.getsize(output_path)
                    print(f"   ✅ PDF生成成功: {file_size} 字节")
                    
                    # 清理测试文件
                    try:
                        os.remove(output_path)
                    except:
                        pass
                else:
                    print(f"   ❌ PDF生成失败")
                    
            except Exception as e:
                print(f"   ❌ PDF生成异常: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ PDF生成器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_gui_save_mechanism():
    """测试GUI保存机制"""
    print("\n🖥️ 测试GUI保存机制...")
    
    try:
        from PyQt5.QtWidgets import QApplication, QFileDialog
        from PyQt5.QtCore import QDir
        
        app = QApplication(sys.argv)
        
        # 测试文件对话框
        print("   测试文件对话框...")
        
        # 获取可用的保存位置
        desktop = QDir.home().absoluteFilePath("Desktop")
        documents = QDir.home().absoluteFilePath("Documents")
        current_dir = QDir.currentPath()
        
        print(f"   桌面路径: {desktop}")
        print(f"   文档路径: {documents}")
        print(f"   当前目录: {current_dir}")
        
        # 检查这些路径是否存在且可写
        for path in [desktop, documents, current_dir]:
            if QDir(path).exists():
                print(f"   ✅ 路径存在: {path}")
            else:
                print(f"   ❌ 路径不存在: {path}")
        
        return True
        
    except Exception as e:
        print(f"❌ GUI保存机制测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_reportlab_dependencies():
    """测试reportlab依赖"""
    print("\n📚 测试reportlab依赖...")
    
    try:
        import reportlab
        print(f"   ✅ reportlab版本: {reportlab.Version}")
        
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        
        print("   ✅ reportlab模块导入成功")
        
        # 测试基本PDF创建
        test_file = os.path.join(tempfile.gettempdir(), f"test_reportlab_{int(time.time())}.pdf")
        
        c = canvas.Canvas(test_file, pagesize=letter)
        c.drawString(100, 750, "Test PDF Generation")
        c.save()
        
        if os.path.exists(test_file):
            print(f"   ✅ 基本PDF创建成功: {test_file}")
            try:
                os.remove(test_file)
            except:
                pass
        else:
            print("   ❌ 基本PDF创建失败")
            
        return True
        
    except Exception as e:
        print(f"❌ reportlab依赖测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始诊断保存问题...")
    print("=" * 60)
    
    # 测试1: 文件保存权限
    print("测试1: 文件保存权限")
    permission_results = test_file_save_permissions()
    
    # 测试2: PDF生成
    print("\n测试2: PDF生成")
    pdf_success = test_pdf_generation_direct()
    
    # 测试3: GUI保存机制
    print("\n测试3: GUI保存机制")
    gui_success = test_gui_save_mechanism()
    
    # 测试4: reportlab依赖
    print("\n测试4: reportlab依赖")
    reportlab_success = test_reportlab_dependencies()
    
    # 总结结果
    print("\n" + "=" * 60)
    print("📋 诊断结果总结:")
    
    print("\n文件保存权限:")
    for location, success in permission_results.items():
        status = "✅ 可写" if success else "❌ 不可写"
        print(f"   {status}: {location}")
    
    print(f"\nPDF生成: {'✅ 成功' if pdf_success else '❌ 失败'}")
    print(f"GUI保存机制: {'✅ 成功' if gui_success else '❌ 失败'}")
    print(f"reportlab依赖: {'✅ 成功' if reportlab_success else '❌ 失败'}")
    
    # 提供解决方案
    print("\n💡 解决方案建议:")
    
    if not any(permission_results.values()):
        print("   ❌ 所有位置都无法写入，可能是权限问题")
        print("   建议: 以管理员身份运行程序")
    elif not pdf_success:
        print("   ❌ PDF生成失败，可能是reportlab问题")
        print("   建议: 重新安装reportlab")
    elif not gui_success:
        print("   ❌ GUI保存机制失败")
        print("   建议: 检查PyQt5安装")
    else:
        print("   ✅ 所有测试都通过，问题可能在GUI逻辑中")
        print("   建议: 检查GUI中的文件对话框处理")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
