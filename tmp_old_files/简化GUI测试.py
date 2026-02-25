#!/usr/bin/env python3
"""
简化GUI测试
测试GUI中的文件保存对话框
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, 
                            QVBoxLayout, QWidget, QFileDialog, QMessageBox)
from PyQt5.QtCore import Qt
from pdf_report_generator import PDFReportGenerator

class SimpleSaveTest(QMainWindow):
    """简化的保存测试窗口"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle('PDF保存测试')
        self.setGeometry(100, 100, 400, 300)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建布局
        layout = QVBoxLayout(central_widget)
        
        # 添加按钮
        self.btn_save_dialog = QPushButton('测试保存对话框')
        self.btn_save_dialog.clicked.connect(self.test_save_dialog)
        layout.addWidget(self.btn_save_dialog)
        
        self.btn_save_direct = QPushButton('测试直接保存')
        self.btn_save_direct.clicked.connect(self.test_save_direct)
        layout.addWidget(self.btn_save_direct)
        
        self.btn_save_temp = QPushButton('保存到临时文件')
        self.btn_save_temp.clicked.connect(self.test_save_temp)
        layout.addWidget(self.btn_save_temp)
        
        self.btn_save_desktop = QPushButton('保存到桌面')
        self.btn_save_desktop.clicked.connect(self.test_save_desktop)
        layout.addWidget(self.btn_save_desktop)
        
        # 初始化PDF生成器
        self.pdf_generator = PDFReportGenerator()
        
        # 创建测试数据
        self.test_data = {
            'analysis_duration': '5分30秒',
            'data_quality': '良好',
            'judgment_result': {
                'credibility_score': 0.75,
                'judgment_label': '中度可信',
                'confidence': 0.8,
                'judgment_description': '根据分析，该对象陈述内容中度可信',
                'modality_scores': {'eye': 0.7, 'facial': 0.8, 'audio': 0.75}
            },
            'eye_metrics': {
                'blink_rate': 22.5,
                'gaze_direction': 'center',
                'pupil_diameter': 0.033,
                'pupil_change_rate': 0.15,
                'abnormality_score': 0.25
            },
            'facial_metrics': {
                'action_units': {'AU4': 0.2, 'AU12': 0.5, 'AU14': 0.1, 'AU15': 0.3, 'AU23': 0.15},
                'head_pose': {'pitch': 1.5, 'yaw': -0.8, 'roll': 0.5},
                'head_movement': {'nod_frequency': 3, 'shake_frequency': 1},
                'abnormality_score': 0.2
            },
            'audio_metrics': {
                'pitch': {'current_pitch': 180.5, 'pitch_change': 15.3},
                'pause': {'pause_count': 5, 'avg_pause_duration': 1.8},
                'abnormality_score': 0.18
            },
            'timeline_analysis': {
                'suspicious_periods': [
                    {
                        'start_time': time.time() - 30,
                        'end_time': time.time() - 25,
                        'duration': 5.0,
                        'severity': '轻微可疑',
                        'credibility': 0.65,
                        'eye_abnormality': 0.3,
                        'facial_abnormality': 0.25,
                        'audio_abnormality': 0.2,
                        'eye_evidence': {'blink_rate': 24.0, 'gaze_changes': 3},
                        'facial_evidence': {'au4_peak': 0.3, 'au15_peak': 0.4},
                        'audio_evidence': {'pitch_change': 18.5, 'pauses': 2}
                    }
                ]
            }
        }
    
    def test_save_dialog(self):
        """测试保存对话框"""
        print("\n📄 测试保存对话框...")
        
        try:
            # 设置默认保存路径
            default_path = os.path.expanduser("~/Desktop")
            if not os.path.exists(default_path):
                default_path = os.getcwd()
            
            # 打开保存对话框
            file_path, _ = QFileDialog.getSaveFileName(
                self, 
                '保存PDF分析报告', 
                os.path.join(default_path, f'对话框测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf'),
                'PDF文件 (*.pdf);;所有文件 (*)'
            )
            
            print(f"   📄 用户选择的文件路径: {file_path}")
            
            if not file_path:
                print("   ℹ️ 用户取消了保存")
                QMessageBox.information(self, '信息', '已取消保存')
                return
            
            # 检查文件目录是否存在
            try:
                output_dir = os.path.dirname(file_path)
                if output_dir and not os.path.exists(output_dir):
                    os.makedirs(output_dir, exist_ok=True)
                    print(f"   ✅ 创建目录: {output_dir}")
                
                # 检查文件写入权限
                try:
                    with open(file_path, 'w') as test_file:
                        test_file.write('test')
                    os.remove(file_path)
                    print("   ✅ 文件权限检查通过")
                except Exception as e:
                    print(f"   ❌ 文件权限检查失败: {e}")
                    # 尝试使用当前目录
                    file_path = os.path.join(os.getcwd(), f'对话框测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
                    print(f"   📄 切换到当前目录: {file_path}")
                    QMessageBox.warning(self, '警告', f'无法写入选择的路径，将保存到：\n{file_path}')
            except Exception as e:
                print(f"   ❌ 目录准备失败: {e}")
                file_path = os.path.join(os.getcwd(), f'对话框测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
                print(f"   📄 使用应急路径: {file_path}")
            
            # 生成PDF报告
            try:
                print(f"   📄 开始生成PDF: {file_path}")
                success = self.pdf_generator.generate_report(self.test_data, file_path)
                
                if success:
                    print("   ✅ PDF报告生成成功！")
                    if os.path.exists(file_path):
                        file_size = os.path.getsize(file_path)
                        print(f"   📊 PDF文件大小: {file_size} 字节")
                        QMessageBox.information(
                            self, 
                            '成功', 
                            f'PDF分析报告已生成！\n\n文件位置：\n{file_path}'
                        )
                    else:
                        print(f"   ❓ 奇怪: 返回成功但文件不存在: {file_path}")
                        QMessageBox.warning(self, '警告', f'报告生成完成但文件未找到：\n{file_path}')
                else:
                    print("   ❌ PDF报告生成失败")
                    QMessageBox.critical(self, '错误', 'PDF报告生成失败，请检查数据完整性！')
            except Exception as e:
                print(f"   ❌ 生成过程异常: {e}")
                import traceback
                traceback.print_exc()
                QMessageBox.critical(self, '错误', f'PDF报告生成异常：\n{str(e)}')
        
        except Exception as e:
            print(f"   ❌ 对话框测试异常: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, '错误', f'测试异常：\n{str(e)}')
    
    def test_save_direct(self):
        """测试直接保存"""
        print("\n📄 测试直接保存...")
        
        file_path = os.path.join(os.getcwd(), f'直接保存测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
        print(f"   📄 保存路径: {file_path}")
        
        try:
            success = self.pdf_generator.generate_report(self.test_data, file_path)
            
            if success and os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ PDF生成成功: {file_path} (大小: {file_size} 字节)")
                QMessageBox.information(self, '成功', f'PDF已保存到：\n{file_path}')
            else:
                print(f"   ❌ PDF生成失败")
                QMessageBox.critical(self, '错误', 'PDF生成失败！')
        except Exception as e:
            print(f"   ❌ 异常: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, '错误', f'异常：\n{str(e)}')
    
    def test_save_temp(self):
        """测试保存到临时文件"""
        print("\n📄 测试保存到临时文件...")
        
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            file_path = tmp.name
        
        print(f"   📄 临时文件路径: {file_path}")
        
        try:
            success = self.pdf_generator.generate_report(self.test_data, file_path)
            
            if success and os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ PDF生成成功: {file_path} (大小: {file_size} 字节)")
                QMessageBox.information(self, '成功', f'PDF已保存到临时文件：\n{file_path}')
            else:
                print(f"   ❌ PDF生成失败")
                QMessageBox.critical(self, '错误', 'PDF生成失败！')
        except Exception as e:
            print(f"   ❌ 异常: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, '错误', f'异常：\n{str(e)}')
    
    def test_save_desktop(self):
        """测试保存到桌面"""
        print("\n📄 测试保存到桌面...")
        
        desktop_path = os.path.expanduser("~/Desktop")
        if not os.path.exists(desktop_path):
            print("   ❌ 桌面路径不存在")
            QMessageBox.warning(self, '警告', '桌面路径不存在！')
            return
        
        file_path = os.path.join(desktop_path, f'桌面测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
        print(f"   📄 桌面文件路径: {file_path}")
        
        try:
            success = self.pdf_generator.generate_report(self.test_data, file_path)
            
            if success and os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ PDF生成成功: {file_path} (大小: {file_size} 字节)")
                QMessageBox.information(self, '成功', f'PDF已保存到桌面：\n{file_path}')
            else:
                print(f"   ❌ PDF生成失败")
                QMessageBox.critical(self, '错误', 'PDF生成失败！')
        except Exception as e:
            print(f"   ❌ 异常: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, '错误', f'异常：\n{str(e)}')

def main():
    """主函数"""
    print("🚀 开始简化GUI测试...")
    print("=" * 60)
    
    app = QApplication(sys.argv)
    window = SimpleSaveTest()
    window.show()
    
    print("✅ 测试窗口已创建")
    print("📋 请点击按钮测试各种保存方式")
    print("=" * 60)
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
