"""
实用型PDF报告生成器
生成直观、易读的测谎分析报告，突出结果和数据
"""

import os
import time
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import HexColor, black, white, red, green, orange, yellow
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.linecharts import HorizontalLineChart
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import tempfile
from datetime import datetime, timedelta

from academic_references import AcademicReferences
from improved_report_generator import ImprovedReportGenerator


class PracticalPDFGenerator:
    """实用型PDF报告生成器"""
    
    def __init__(self):
        """初始化生成器"""
        self.setup_styles()
        self.references_used = []  # 记录使用的文献
        self.temp_image_files = []  # 临时图像文件列表
        self.improved_generator = ImprovedReportGenerator()  # 改进的报告生成器
        
    def setup_styles(self):
        """设置样式"""
        # 注册中文字体
        try:
            pdfmetrics.registerFont(TTFont('MicrosoftYaHei', 'C:/Windows/Fonts/msyh.ttc'))
            self.chinese_font = 'MicrosoftYaHei'
        except:
            self.chinese_font = 'Helvetica'
        
        # 创建样式
        self.styles = getSampleStyleSheet()
        
        # 主标题样式 - 优化版
        self.styles.add(ParagraphStyle(
            name='MainTitle',
            parent=self.styles['Heading1'],
            fontName=self.chinese_font,
            fontSize=24,  # 稍微加大
            textColor=HexColor('#1A2B5B'),
            spaceAfter=25,
            spaceBefore=10,
            alignment=TA_CENTER,
            bold=True,
            leading=32  # 行高
        ))
        
        # 大号结果标题 - 优化版
        self.styles.add(ParagraphStyle(
            name='ResultTitle',
            parent=self.styles['Heading1'],
            fontName=self.chinese_font,
            fontSize=18,
            textColor=HexColor('#1A2B5B'),
            spaceAfter=18,
            spaceBefore=15,
            bold=True,
            leading=24
        ))
        
        # 章节标题 - 优化版
        self.styles.add(ParagraphStyle(
            name='SectionTitle',
            parent=self.styles['Heading2'],
            fontName=self.chinese_font,
            fontSize=14,
            textColor=HexColor('#2A3B6B'),
            spaceAfter=12,
            spaceBefore=18,
            bold=True,
            leading=20
        ))
        
        # 小节标题
        self.styles.add(ParagraphStyle(
            name='SubTitle',
            parent=self.styles['Heading3'],
            fontName=self.chinese_font,
            fontSize=12,
            textColor=HexColor('#4A5B8B'),
            spaceAfter=8,
            spaceBefore=10,
            bold=True
        ))
        
        # 正文样式 - 优化版
        self.styles.add(ParagraphStyle(
            name='CustomBodyText',
            parent=self.styles['Normal'],
            fontName=self.chinese_font,
            fontSize=10,
            leading=15,  # 增加行高，更易读
            alignment=TA_LEFT,
            spaceAfter=8
        ))
        
        # 学术引用样式 - 优化版
        self.styles.add(ParagraphStyle(
            name='Academic',
            parent=self.styles['Normal'],
            fontName=self.chinese_font,
            fontSize=9,
            leading=14,  # 增加行高
            textColor=HexColor('#555555'),  # 稍微加深颜色
            alignment=TA_JUSTIFY,
            leftIndent=12,
            rightIndent=12,
            spaceAfter=6,
            firstLineIndent=0
        ))
    
    def add_citation(self, ref_key):
        """添加文献引用"""
        if ref_key not in self.references_used:
            self.references_used.append(ref_key)
        ref = AcademicReferences.get_reference(ref_key)
        return f"({ref.get('authors', '').split(',')[0].split('.')[0]}, {ref.get('year', '')})"
    
    def generate_report(self, data, output_path):
        """
        生成实用型报告
        
        Args:
            data: 分析数据
            output_path: 输出路径
            
        Returns:
            bool: 生成成功返回True，失败返回False
        """
        try:
            print(f"[PDF生成器] 开始生成报告，目标路径: {output_path}")
            
            # 验证输出路径
            import os
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                print(f"[PDF生成器] 创建目录: {output_dir}")
                try:
                    os.makedirs(output_dir, exist_ok=True)
                except Exception as e:
                    print(f"[PDF生成器] 创建目录失败: {e}")
            
            # 重置引用文献列表
            self.references_used = []
            
            print(f"[PDF生成器] 创建文档模板...")
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=50,
                leftMargin=50,
                topMargin=50,
                bottomMargin=50
            )
            print(f"[PDF生成器] 文档模板创建成功")
            
            story = []
            
            # ==================== 1. 标题页 ====================
            print("[PDF生成器] 生成标题页...")
            try:
                title_elements = self._generate_title_page(data)
                story.extend(title_elements)
                story.append(Spacer(1, 0.3*inch))
                print(f"[PDF生成器] 标题页生成成功，元素数: {len(title_elements)}")
            except Exception as e:
                print(f"[PDF生成器] 标题页生成失败: {e}")
                import traceback
                traceback.print_exc()
            
            # ==================== 2. 研判结果（最重要） ====================
            print("[PDF生成器] 生成研判结果...")
            try:
                judgment_elements = self._generate_judgment_result(data)
                story.extend(judgment_elements)
                story.append(Spacer(1, 0.2*inch))
                print(f"[PDF生成器] 研判结果生成成功，元素数: {len(judgment_elements)}")
            except Exception as e:
                print(f"[PDF生成器] 研判结果生成失败: {e}")
                import traceback
                traceback.print_exc()
            
            # ==================== 3. 各模块检测数据 ====================
            print("[PDF生成器] 生成模块数据...")
            try:
                module_elements = self._generate_module_data(data)
                story.extend(module_elements)
                story.append(PageBreak())
                print(f"[PDF生成器] 模块数据生成成功，元素数: {len(module_elements)}")
            except Exception as e:
                print(f"[PDF生成器] 模块数据生成失败: {e}")
                import traceback
                traceback.print_exc()
            
            # ==================== 4. 判断依据（学术性） ====================
            print("[PDF生成器] 生成学术依据...")
            try:
                academic_elements = self._generate_academic_basis(data)
                story.extend(academic_elements)
                story.append(PageBreak())
                print(f"[PDF生成器] 学术依据生成成功，元素数: {len(academic_elements)}")
            except Exception as e:
                print(f"[PDF生成器] 学术依据生成失败: {e}")
                import traceback
                traceback.print_exc()
            
            # ==================== 5. 前10个最可疑时间段 ====================
            print("[PDF生成器] 生成可疑时间段...")
            try:
                moments_elements = self._generate_suspicious_moments(data)
                story.extend(moments_elements)
                story.append(Spacer(1, 0.2*inch))
                print(f"[PDF生成器] 可疑时间段生成成功，元素数: {len(moments_elements)}")
            except Exception as e:
                print(f"[PDF生成器] 可疑时间段生成失败: {e}")
                import traceback
                traceback.print_exc()
            
            # ==================== 6. 健康风险检测 ====================
            print("[PDF生成器] 生成健康风险评估...")
            try:
                health_elements = self._generate_health_risks(data)
                story.extend(health_elements)
                print(f"[PDF生成器] 健康风险评估生成成功，元素数: {len(health_elements)}")
            except Exception as e:
                print(f"[PDF生成器] 健康风险评估生成失败: {e}")
                import traceback
                traceback.print_exc()
            
            # 检查是否有内容
            if len(story) == 0:
                print("[PDF生成器] 警告: 没有内容可以生成")
                # 添加一个基本的错误页面
                from reportlab.platypus import Paragraph
                error_text = Paragraph(
                    "报告生成失败：没有足够的数据",
                    self.styles['CustomBodyText']
                )
                story.append(error_text)
            
            # 生成PDF
            print(f"[PDF生成器] 构建PDF文档，内容元素数: {len(story)}")
            try:
                doc.build(story)
                print("[PDF生成器] PDF文档构建完成")
            except Exception as build_error:
                print(f"[PDF生成器] PDF文档构建失败: {build_error}")
                import traceback
                traceback.print_exc()
                return False
            
            # 验证文件是否生成
            import os
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"[PDF生成器] 生成成功！文件大小: {file_size} 字节")
                print(f"[PDF生成器] 引用文献数: {len(self.references_used)}")
                
                # 清理临时图像文件
                self._cleanup_temp_files()
                print(f"[PDF生成器] 已清理临时文件")
                
                return True
            else:
                print("[PDF生成器] 错误: 文件未生成")
                # 清理临时图像文件
                self._cleanup_temp_files()
                return False
                
        except Exception as e:
            print(f"[PDF生成器] 生成失败，异常: {e}")
            import traceback
            traceback.print_exc()
            
            # 清理临时图像文件
            self._cleanup_temp_files()
            
            return False
    
    def _generate_title_page(self, data):
        """生成简洁的标题页"""
        elements = []
        
        elements.append(Spacer(1, 0.3*inch))
        
        # 主标题
        title = Paragraph(
            '"AI心鉴"陈述可信度研判报告',
            self.styles['MainTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.1*inch))
        
        # 报告信息 - 优化版
        report_time = datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')
        info_data = [
            ['报告编号:', f'Report_{int(time.time())}'],
            ['生成时间:', report_time],
            ['系统版本:', 'AI心鉴 v2.0']
        ]
        
        info_table = Table(info_data, colWidths=[1.8*inch, 4.2*inch])
        info_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), self.chinese_font, 11),  # 字体加大
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('TEXTCOLOR', (0, 0), (0, -1), HexColor('#666666')),
            ('TEXTCOLOR', (1, 0), (1, -1), HexColor('#1A2B5B')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (1, 0), (1, -1), 12),  # 增加左边距
        ]))
        elements.append(info_table)
        
        return elements
    
    def _generate_judgment_result(self, data):
        """生成研判结果（最重要的部分）"""
        elements = []
        
        elements.append(Paragraph('一、研判结果', self.styles['ResultTitle']))
        elements.append(Spacer(1, 0.2*inch))  # 修复BUG1: 在标题后增加间距
        
        judgment = data.get('judgment_result', {})
        credibility = judgment.get('credibility_score', 0)
        judgment_label = judgment.get('judgment_label', '未知')
        confidence = judgment.get('confidence', 0)
        
        # 根据可信度设置颜色
        if credibility >= 0.7:
            result_color = HexColor('#2ECC71')  # 绿色
            result_text = '✓ 可信'
        elif credibility >= 0.4:
            result_color = HexColor('#F39C12')  # 橙色
            result_text = '△ 存疑'
        else:
            result_color = HexColor('#E74C3C')  # 红色
            result_text = '✗ 不可信'
        
        # 大号结果显示 - 增加视觉效果
        result_style = ParagraphStyle(
            name='BigResult',
            parent=self.styles['Normal'],
            fontName=self.chinese_font,
            fontSize=40,  # 增大字号
            textColor=result_color,
            alignment=TA_CENTER,
            spaceAfter=20,  # 修复BUG1: 增加下方间距
            spaceBefore=15,  # 修复BUG1: 增加上方间距
            bold=True
        )
        
        elements.append(Paragraph(result_text, result_style))
        elements.append(Spacer(1, 0.25*inch))  # 修复BUG1: 增加与表格之间的间距
        
        # 详细评分表 - 优化列宽和样式
        score_data = [
            ['评估项目', '数值', '评级'],
            ['可信度评分', f'{credibility:.1%}', self._get_rating(credibility)],
            ['判断结论', judgment_label, ''],
            ['系统置信度', f'{confidence:.1%}', self._get_rating(confidence)]
        ]
        
        # 调整列宽：增加第二列宽度，避免文字被截断
        score_table = Table(score_data, colWidths=[1.8*inch, 2.0*inch, 1.2*inch])
        score_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), self.chinese_font, 11),
            ('FONTNAME', (0, 0), (-1, 0), self.chinese_font),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1A2B5B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1.5, HexColor('#CCCCCC')),  # 稍微加粗边框
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#F8F8F8')]),  # 更柔和的背景色
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),  # 增加内边距
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(score_table)
        
        return elements
    
    def _get_rating(self, score):
        """根据分数获取评级"""
        if score >= 0.8:
            return '★★★★★'
        elif score >= 0.6:
            return '★★★★☆'
        elif score >= 0.4:
            return '★★★☆☆'
        elif score >= 0.2:
            return '★★☆☆☆'
        else:
            return '★☆☆☆☆'
    
    def _generate_chart_image(self, chart_type, data, title):
        """
        生成图表图像并返回临时文件路径
        
        Args:
            chart_type: 图表类型 ('bar', 'line', 'radar')
            data: 数据字典
            title: 图表标题
            
        Returns:
            str: 临时图像文件路径
        """
        try:
            # 创建图表
            fig, ax = plt.subplots(figsize=(6, 3), dpi=100, facecolor='white')
            
            # 配置中文字体
            plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
            plt.rcParams['axes.unicode_minus'] = False
            
            if chart_type == 'bar':
                # 柱状图
                keys = list(data.keys())
                values = list(data.values())
                colors = ['#2ECC71' if v < 0.3 else '#F39C12' if v < 0.6 else '#E74C3C' for v in values]
                ax.bar(keys, values, color=colors, alpha=0.7, edgecolor='black')
                ax.set_ylabel('数值')
                ax.set_ylim([0, max(values) * 1.2 if values else 1])
                plt.xticks(rotation=15, ha='right')
                
            elif chart_type == 'line':
                # 折线图（适用于时序数据）
                keys = list(data.keys())
                values = list(data.values())
                ax.plot(keys, values, marker='o', linewidth=2, markersize=6, color='#3498DB')
                ax.fill_between(range(len(keys)), values, alpha=0.3, color='#3498DB')
                ax.set_ylabel('数值')
                ax.grid(True, alpha=0.3)
                plt.xticks(rotation=15, ha='right')
                
            elif chart_type == 'radar':
                # 雷达图
                categories = list(data.keys())
                values = list(data.values())
                
                # 计算角度
                angles = [n / float(len(categories)) * 2 * 3.14159 for n in range(len(categories))]
                values += values[:1]  # 闭合图形
                angles += angles[:1]
                
                ax = plt.subplot(111, projection='polar')
                ax.plot(angles, values, 'o-', linewidth=2, color='#3498DB')
                ax.fill(angles, values, alpha=0.25, color='#3498DB')
                ax.set_xticks(angles[:-1])
                ax.set_xticklabels(categories, size=9)
                ax.set_ylim([0, 1])
                ax.grid(True)
            
            ax.set_title(title, fontsize=11, fontweight='bold', pad=15)
            plt.tight_layout()
            
            # 保存到临时文件
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
            plt.savefig(temp_file.name, format='png', dpi=100, bbox_inches='tight', facecolor='white')
            plt.close(fig)
            
            # 记录临时文件以便后续清理
            self.temp_image_files.append(temp_file.name)
            
            return temp_file.name
            
        except Exception as e:
            print(f"[PDF生成器] 生成图表图像失败: {e}")
            import traceback
            traceback.print_exc()
            plt.close('all')
            return None
    
    def _cleanup_temp_files(self):
        """清理临时图像文件"""
        for file_path in self.temp_image_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
        self.temp_image_files = []
    
    def _generate_module_data(self, data):
        """生成各模块检测数据"""
        elements = []
        
        elements.append(Paragraph('二、各模块检测数据', self.styles['ResultTitle']))
        
        # 1. 眼部行为分析
        elements.append(Paragraph('2.1 眼部行为分析', self.styles['SectionTitle']))
        eye_metrics = data.get('eye_metrics', {})
        
        eye_data = [
            ['指标', '检测值', '正常范围', '状态'],
            ['眨眼频率', f"{eye_metrics.get('blink_rate', 0):.1f} 次/分", '15-20 次/分', 
             self._get_status(eye_metrics.get('blink_rate', 0), 15, 20)],
            ['眨眼总数', f"{eye_metrics.get('blink_count', 0)} 次", '-', '-'],
            ['凝视方向', eye_metrics.get('gaze_direction', 'center'), 'center', 
             '正常' if eye_metrics.get('gaze_direction', 'center') == 'center' else '异常'],
            ['瞳孔直径', f"{eye_metrics.get('pupil_diameter', 0):.2f}", '3-7', '-'],
            ['瞳孔变化率', f"{eye_metrics.get('pupil_change', 0):+.1f}%", '±10%', 
             self._get_status(abs(eye_metrics.get('pupil_change', 0)), 0, 10)],
            ['异常评分', f"{eye_metrics.get('abnormality_score', 0):.2f}", '<0.3', 
             self._get_status(eye_metrics.get('abnormality_score', 0), 0, 0.3)]
        ]
        
        eye_table = self._create_data_table(eye_data)
        elements.append(eye_table)
        elements.append(Spacer(1, 0.1*inch))
        
        # 修复BUG3: 添加眼部行为可视化图表
        try:
            eye_chart_data = {
                '眨眼频率': eye_metrics.get('blink_rate', 0) / 20,  # 归一化到0-1
                '凝视稳定': 1 - eye_metrics.get('gaze_avoidance', 0),
                '瞳孔变化': abs(eye_metrics.get('pupil_change', 0)) / 20,  # 归一化
            }
            eye_chart_path = self._generate_chart_image('bar', eye_chart_data, '眼部行为指标（归一化）')
            if eye_chart_path and os.path.exists(eye_chart_path):
                eye_chart_img = Image(eye_chart_path, width=5*inch, height=2.5*inch)
                elements.append(eye_chart_img)
                elements.append(Spacer(1, 0.1*inch))
        except Exception as e:
            print(f"[PDF生成器] 眼部图表生成失败: {e}")
        
        # 2. 面部表情分析
        elements.append(Paragraph('2.2 面部表情分析', self.styles['SectionTitle']))
        facial_metrics = data.get('facial_metrics', {})
        action_units = facial_metrics.get('action_units', {})
        head_pose = facial_metrics.get('head_pose', {})
        
        facial_data = [
            ['指标', '检测值', '正常范围', '状态'],
            ['AU4 (眉头紧锁)', f"{action_units.get('AU4', 0):.2f}", '<0.5', 
             self._get_status(action_units.get('AU4', 0), 0, 0.5)],
            ['AU12 (微笑)', f"{action_units.get('AU12', 0):.2f}", '>0.3', 
             '正常' if action_units.get('AU12', 0) > 0.3 else '异常'],
            ['AU14 (嘴角收紧)', f"{action_units.get('AU14', 0):.2f}", '<0.4', 
             self._get_status(action_units.get('AU14', 0), 0, 0.4)],
            ['头部姿态-俯仰', f"{head_pose.get('pitch', 0):.1f}°", '±15°', 
             self._get_status(abs(head_pose.get('pitch', 0)), 0, 15)],
            ['头部姿态-偏航', f"{head_pose.get('yaw', 0):.1f}°", '±15°', 
             self._get_status(abs(head_pose.get('yaw', 0)), 0, 15)],
            ['点头频率', f"{facial_metrics.get('nod_frequency', 0):.1f} 次/分", '<5', 
             self._get_status(facial_metrics.get('nod_frequency', 0), 0, 5)],
            ['异常评分', f"{facial_metrics.get('abnormality_score', 0):.2f}", '<0.3', 
             self._get_status(facial_metrics.get('abnormality_score', 0), 0, 0.3)]
        ]
        
        facial_table = self._create_data_table(facial_data)
        elements.append(facial_table)
        elements.append(Spacer(1, 0.1*inch))
        
        # 修复BUG3: 添加面部表情可视化图表
        try:
            au_data = {
                'AU4': action_units.get('AU4', 0),
                'AU12': action_units.get('AU12', 0),
                'AU14': action_units.get('AU14', 0),
                'AU15': action_units.get('AU15', 0),
                'AU23': action_units.get('AU23', 0)
            }
            facial_chart_path = self._generate_chart_image('bar', au_data, '面部动作单元(AU)强度')
            if facial_chart_path and os.path.exists(facial_chart_path):
                facial_chart_img = Image(facial_chart_path, width=5*inch, height=2.5*inch)
                elements.append(facial_chart_img)
                elements.append(Spacer(1, 0.1*inch))
        except Exception as e:
            print(f"[PDF生成器] 面部图表生成失败: {e}")
        
        # 3. 语音特征分析
        elements.append(Paragraph('2.3 语音特征分析', self.styles['SectionTitle']))
        audio_metrics = data.get('audio_metrics', {})
        pitch_data = audio_metrics.get('pitch', {})
        pause_data = audio_metrics.get('pause', {})
        
        audio_data = [
            ['指标', '检测值', '正常范围', '状态'],
            ['当前音调', f"{pitch_data.get('current_pitch', 0):.1f} Hz", '85-255 Hz', 
             self._get_status(pitch_data.get('current_pitch', 0), 85, 255)],
            ['音调变化', f"{pitch_data.get('pitch_change', 0):+.1f} Hz", '±30 Hz', 
             self._get_status(abs(pitch_data.get('pitch_change', 0)), 0, 30)],
            ['停顿次数', f"{pause_data.get('pause_count', 0)} 次/分", '<10', 
             self._get_status(pause_data.get('pause_count', 0), 0, 10)],
            ['平均停顿', f"{pause_data.get('avg_pause_duration', 0):.2f} 秒", '<1.5秒', 
             self._get_status(pause_data.get('avg_pause_duration', 0), 0, 1.5)],
            ['语音能量', f"{audio_metrics.get('energy', 0):.2f}", '>0.3', 
             '正常' if audio_metrics.get('energy', 0) > 0.3 else '异常'],
            ['异常评分', f"{audio_metrics.get('abnormality_score', 0):.2f}", '<0.3', 
             self._get_status(audio_metrics.get('abnormality_score', 0), 0, 0.3)]
        ]
        
        audio_table = self._create_data_table(audio_data)
        elements.append(audio_table)
        elements.append(Spacer(1, 0.1*inch))
        
        # 修复BUG3: 添加语音特征可视化图表
        try:
            audio_chart_data = {
                '音调': pitch_data.get('current_pitch', 0) / 300,  # 归一化
                '停顿': pause_data.get('pause_count', 0) / 15,  # 归一化
                '能量': audio_metrics.get('energy', 0),
                '异常': audio_metrics.get('abnormality_score', 0)
            }
            audio_chart_path = self._generate_chart_image('bar', audio_chart_data, '语音特征指标（归一化）')
            if audio_chart_path and os.path.exists(audio_chart_path):
                audio_chart_img = Image(audio_chart_path, width=5*inch, height=2.5*inch)
                elements.append(audio_chart_img)
                elements.append(Spacer(1, 0.1*inch))
        except Exception as e:
            print(f"[PDF生成器] 语音图表生成失败: {e}")
        
        # 4. 肢体语言分析
        elements.append(Paragraph('2.4 肢体语言分析', self.styles['SectionTitle']))
        body_metrics = data.get('body_metrics', {})
        
        body_data = [
            ['指标', '检测值', '正常范围', '状态'],
            ['姿势变化', f"{body_metrics.get('posture_change', 0):.2f}", '<0.5', 
             self._get_status(body_metrics.get('posture_change', 0), 0, 0.5)],
            ['手臂活动', f"{body_metrics.get('arm_activity', 0):.2f}", '<0.6', 
             self._get_status(body_metrics.get('arm_activity', 0), 0, 0.6)],
            ['手接触面部', f"{body_metrics.get('hand_to_face', 0):.2f}", '<0.3', 
             self._get_status(body_metrics.get('hand_to_face', 0), 0, 0.3)],
            ['肩部紧张度', f"{body_metrics.get('shoulder_tension', 0):.2f}", '<0.5', 
             self._get_status(body_metrics.get('shoulder_tension', 0), 0, 0.5)],
            ['身体不对称', f"{body_metrics.get('body_asymmetry', 0):.2f}", '<0.4', 
             self._get_status(body_metrics.get('body_asymmetry', 0), 0, 0.4)],
            ['防御姿势', f"{body_metrics.get('barrier_gestures', 0):.2f}", '<0.3', 
             self._get_status(body_metrics.get('barrier_gestures', 0), 0, 0.3)],
            ['异常评分', f"{body_metrics.get('abnormality_score', 0):.2f}", '<0.3', 
             self._get_status(body_metrics.get('abnormality_score', 0), 0, 0.3)]
        ]
        
        body_table = self._create_data_table(body_data)
        elements.append(body_table)
        elements.append(Spacer(1, 0.1*inch))
        
        # 修复BUG3: 添加肢体语言可视化图表
        try:
            body_chart_data = {
                '姿势变化': body_metrics.get('posture_change', 0),
                '手臂活动': body_metrics.get('arm_activity', 0),
                '手触面部': body_metrics.get('hand_to_face', 0),
                '肩部紧张': body_metrics.get('shoulder_tension', 0),
                '身体不对称': body_metrics.get('body_asymmetry', 0),
                '防御姿势': body_metrics.get('barrier_gestures', 0)
            }
            body_chart_path = self._generate_chart_image('bar', body_chart_data, '肢体语言指标')
            if body_chart_path and os.path.exists(body_chart_path):
                body_chart_img = Image(body_chart_path, width=5*inch, height=2.5*inch)
                elements.append(body_chart_img)
                elements.append(Spacer(1, 0.1*inch))
        except Exception as e:
            print(f"[PDF生成器] 肢体图表生成失败: {e}")
        
        # 5. 心率与脉搏分析
        elements.append(Paragraph('2.5 心率与脉搏分析', self.styles['SectionTitle']))
        heart_metrics = data.get('heart_metrics', {})
        
        heart_data = [
            ['指标', '检测值', '正常范围', '状态'],
            ['当前心率', f"{heart_metrics.get('heart_rate', 0):.0f} BPM", '60-100 BPM', 
             self._get_status(heart_metrics.get('heart_rate', 0), 60, 100) if heart_metrics.get('heart_rate', 0) > 0 else '-'],
            ['平均心率', f"{heart_metrics.get('avg_heart_rate', 0):.0f} BPM", '60-100 BPM', 
             self._get_status(heart_metrics.get('avg_heart_rate', 0), 60, 100) if heart_metrics.get('avg_heart_rate', 0) > 0 else '-'],
            ['心率变异性', f"{heart_metrics.get('hrv', 0):.1f}", '>20', 
             '正常' if heart_metrics.get('hrv', 0) > 20 else '偏低' if heart_metrics.get('hrv', 0) > 0 else '-'],
            ['检测置信度', f"{heart_metrics.get('confidence', 0):.1%}", '>50%', 
             '良好' if heart_metrics.get('confidence', 0) > 0.5 else '一般' if heart_metrics.get('confidence', 0) > 0 else '-'],
            ['异常评分', f"{heart_metrics.get('abnormality_score', 0):.2f}", '<0.3', 
             self._get_status(heart_metrics.get('abnormality_score', 0), 0, 0.3)]
        ]
        
        heart_table = self._create_data_table(heart_data)
        elements.append(heart_table)
        elements.append(Spacer(1, 0.1*inch))
        
        # 修复BUG3: 添加心率可视化图表
        try:
            if heart_metrics.get('heart_rate', 0) > 0:
                heart_chart_data = {
                    '当前心率': heart_metrics.get('heart_rate', 0) / 120,  # 归一化
                    '平均心率': heart_metrics.get('avg_heart_rate', 0) / 120,
                    '心率变异': heart_metrics.get('hrv', 0) / 50,
                    '置信度': heart_metrics.get('confidence', 0)
                }
                heart_chart_path = self._generate_chart_image('bar', heart_chart_data, '心率指标（归一化）')
                if heart_chart_path and os.path.exists(heart_chart_path):
                    heart_chart_img = Image(heart_chart_path, width=5*inch, height=2.5*inch)
                    elements.append(heart_chart_img)
                    elements.append(Spacer(1, 0.1*inch))
        except Exception as e:
            print(f"[PDF生成器] 心率图表生成失败: {e}")
        
        return elements
    
    def _get_status(self, value, min_val, max_val):
        """根据数值判断状态"""
        if value == 0:
            return '-'
        if min_val <= value <= max_val:
            return '✓ 正常'
        else:
            return '✗ 异常'
    
    def _create_data_table(self, data):
        """创建数据表格 - 优化版"""
        # 优化列宽分配：指标名称更宽，状态列适中
        table = Table(data, colWidths=[2.0*inch, 1.4*inch, 1.4*inch, 1.2*inch])
        table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), self.chinese_font, 10),  # 字体稍大一点
            ('FONTNAME', (0, 0), (-1, 0), self.chinese_font),
            ('FONTSIZE', (0, 0), (-1, 0), 11),  # 表头字体加大
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2A3B6B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#CCCCCC')),  # 边框加粗
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#F8F8F8')]),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),  # 增加内边距
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        return table
    
    def _generate_academic_basis(self, data):
        """生成判断依据（保留学术性）"""
        elements = []
        
        elements.append(Paragraph('三、判断依据与学术基础', self.styles['ResultTitle']))
        
        judgment = data.get('judgment_result', {})
        credibility = judgment.get('credibility_score', 0)
        
        # 3.1 综合评估模型
        elements.append(Paragraph('3.1 多模态融合评估模型', self.styles['SectionTitle']))
        
        model_text = f"""
        本系统采用多模态融合的方法对陈述可信度进行综合评估。根据DePaulo等人{self.add_citation('depaulo2003')}
        的元分析研究，单一指标的测谎准确率有限，而多模态融合能够显著提高检测准确性。
        
        系统整合了以下五个维度的信息：
        <br/>• <b>眼部行为</b>：基于Porter & Ten Brinke{self.add_citation('porter2008')}关于认知负荷与眨眼模式的研究
        <br/>• <b>面部表情</b>：采用Ekman的面部动作编码系统（FACS）{self.add_citation('ekman1978')}
        <br/>• <b>语音特征</b>：参考Newman等人{self.add_citation('newman2003')}关于欺骗性陈述的语言线索研究
        <br/>• <b>肢体语言</b>：基于Navarro & Karlins{self.add_citation('navarro2008')}的非言语行为分析
        <br/>• <b>生理信号</b>：使用远程光体积描记法（rPPG）{self.add_citation('verkruysse2008')}检测心率变化
        """
        
        elements.append(Paragraph(model_text, self.styles['Academic']))
        elements.append(Spacer(1, 0.1*inch))
        
        # 3.2 关键指标分析
        elements.append(Paragraph('3.2 关键指标的科学依据', self.styles['SectionTitle']))
        
        eye_metrics = data.get('eye_metrics', {})
        facial_metrics = data.get('facial_metrics', {})
        audio_metrics = data.get('audio_metrics', {})
        body_metrics = data.get('body_metrics', {})
        heart_metrics = data.get('heart_metrics', {})
        
        # 眼部行为依据
        if eye_metrics.get('abnormality_score', 0) > 0.3:
            eye_text = f"""
            <b>眼部行为异常（评分: {eye_metrics.get('abnormality_score', 0):.2f}）：</b>
            检测到的眨眼频率为{eye_metrics.get('blink_rate', 0):.1f}次/分钟。
            根据Porter & Ten Brinke{self.add_citation('porter2008')}的研究，撒谎时的认知负荷会导致眨眼模式改变。
            正常眨眼频率为15-20次/分钟，偏离该范围可能表示心理压力或认知努力增加。
            此外，Mann等人{self.add_citation('mann2002')}发现，视线方向的异常变化与欺骗行为存在关联。
            """
            elements.append(Paragraph(eye_text, self.styles['Academic']))
            elements.append(Spacer(1, 0.05*inch))
        
        # 面部表情依据
        if facial_metrics.get('abnormality_score', 0) > 0.3:
            facial_text = f"""
            <b>面部表情异常（评分: {facial_metrics.get('abnormality_score', 0):.2f}）：</b>
            系统检测到AU4（眉头紧锁）强度为{facial_metrics.get('action_units', {}).get('AU4', 0):.2f}。
            根据Ekman & Friesen{self.add_citation('ekman1978')}的面部动作编码系统（FACS），
            AU4通常与焦虑、困惑或认知努力相关。Vrij{self.add_citation('vrij2008')}的研究表明，
            欺骗时的认知负荷会在面部产生微表情泄漏，特别是在眉部和嘴部区域。
            """
            elements.append(Paragraph(facial_text, self.styles['Academic']))
            elements.append(Spacer(1, 0.05*inch))
        
        # 语音特征依据
        if audio_metrics.get('abnormality_score', 0) > 0.3:
            audio_text = f"""
            <b>语音特征异常（评分: {audio_metrics.get('abnormality_score', 0):.2f}）：</b>
            语音分析显示停顿次数为{audio_metrics.get('pause', {}).get('pause_count', 0)}次/分钟。
            Newman等人{self.add_citation('newman2003')}的研究指出，欺骗性陈述往往伴随更多的停顿、
            词汇重复和填充词（如"嗯"、"那个"）。DePaulo等人{self.add_citation('depaulo2003')}的元分析
            也发现，撒谎者的语音音调和语速会发生变化，这是由于情绪唤醒和认知负荷增加所致。
            """
            elements.append(Paragraph(audio_text, self.styles['Academic']))
            elements.append(Spacer(1, 0.05*inch))
        
        # 肢体语言依据
        if body_metrics.get('abnormality_score', 0) > 0.3:
            body_text = f"""
            <b>肢体语言异常（评分: {body_metrics.get('abnormality_score', 0):.2f}）：</b>
            检测到手接触面部频率为{body_metrics.get('hand_to_face', 0):.2f}，肩部紧张度为{body_metrics.get('shoulder_tension', 0):.2f}。
            Navarro & Karlins{self.add_citation('navarro2008')}在《FBI教你读心术》中指出，
            这些自我安抚行为（如触摸面部、摩擦颈部）通常是压力和不适的信号。
            Vrij{self.add_citation('vrij2008')}的研究也表明，欺骗时的身体动作会减少，
            因为撒谎者会有意识地控制自己的行为以避免暴露。
            """
            elements.append(Paragraph(body_text, self.styles['Academic']))
            elements.append(Spacer(1, 0.05*inch))
        
        # 心率变化依据
        if heart_metrics.get('abnormality_score', 0) > 0.3:
            heart_text = f"""
            <b>心率变化异常（评分: {heart_metrics.get('abnormality_score', 0):.2f}）：</b>
            通过rPPG技术{self.add_citation('verkruysse2008')}检测到平均心率为{heart_metrics.get('avg_heart_rate', 0):.0f} BPM。
            Poh等人{self.add_citation('poh2010')}验证了远程光体积描记法在非接触式生理监测中的有效性。
            心率升高和心率变异性（HRV）降低是自主神经系统激活的标志，通常与情绪唤醒和压力相关。
            研究表明，欺骗行为会引发情绪反应，进而导致心率和皮肤电反应的变化。
            """
            elements.append(Paragraph(heart_text, self.styles['Academic']))
            elements.append(Spacer(1, 0.05*inch))
        
        # 3.3 局限性说明
        elements.append(Paragraph('3.3 系统局限性', self.styles['SectionTitle']))
        
        limitation_text = f"""
        需要强调的是，根据Bond & DePaulo{self.add_citation('bond2006')}的研究，
        人类测谎的平均准确率仅为54%，略高于随机猜测。本系统虽然采用了多模态融合和机器学习技术，
        但仍存在以下局限性：
        
        <br/>• <b>个体差异</b>：不同个体的基线行为差异较大
        <br/>• <b>情境因素</b>：紧张、疲劳等因素可能产生与欺骗相似的信号
        <br/>• <b>文化差异</b>：不同文化背景下的非言语行为存在差异
        <br/>• <b>训练对抗</b>：受过训练的个体可能能够控制某些行为指标
        
        <br/>因此，本系统应作为辅助工具使用，而非作为唯一或决定性的判断依据。
        """
        
        elements.append(Paragraph(limitation_text, self.styles['Academic']))
        
        return elements
    
    def _generate_suspicious_moments(self, data):
        """生成前10个最可疑的时间段（卡片式格式，无表格）"""
        elements = []
        
        elements.append(Paragraph('四、可疑时间段详细分析', self.styles['ResultTitle']))
        elements.append(Spacer(1, 0.15*inch))
        
        # 从timeline_analysis中提取可疑时间段
        timeline_analysis = data.get('timeline_analysis', [])
        
        if not timeline_analysis or len(timeline_analysis) == 0:
            elements.append(Paragraph('暂无时间线分析数据（分析时长可能不足，建议至少分析30秒）', 
                                     self.styles['CustomBodyText']))
            return elements
        
        # 过滤掉非字典元素
        valid_timeline = [item for item in timeline_analysis if isinstance(item, dict)]
        
        if not valid_timeline:
            elements.append(Paragraph('暂无有效时间线分析数据', self.styles['CustomBodyText']))
            return elements
        
        # 按可信度评分排序，找出最可疑的（分数最低的）时间段
        try:
            suspicious_moments = sorted(valid_timeline, key=lambda x: x.get('credibility', 1.0))[:10]
        except Exception as e:
            print(f"[PDF生成器] 排序可疑时间段错误: {e}")
            suspicious_moments = valid_timeline[:10]
        
        print(f"[PDF生成器] 可疑时间段数量: {len(suspicious_moments)}")
        
        if not suspicious_moments:
            elements.append(Paragraph('暂无可疑时间段数据', self.styles['CustomBodyText']))
            return elements
        
        # 生成卡片式布局
        for idx, moment in enumerate(suspicious_moments, 1):
            if not isinstance(moment, dict):
                continue
            
            # 生成单个可疑时间段的卡片
            card_elements = self._generate_moment_card(moment, idx, data)
            elements.extend(card_elements)
            
            # 添加分隔线（除了最后一个）
            if idx < len(suspicious_moments):
                elements.append(Spacer(1, 0.15*inch))
        
        return elements
    
    def _generate_moment_card(self, moment, rank, data):
        """
        生成单个可疑时间段的卡片
        
        Args:
            moment: 时间段数据
            rank: 排名
            data: 完整报告数据（用于提取音频）
            
        Returns:
            List: PDF元素列表
        """
        elements = []
        
        # 卡片标题
        card_title_style = ParagraphStyle(
            name=f'CardTitle{rank}',
            parent=self.styles['SectionTitle'],
            fontSize=13,
            textColor=HexColor('#E74C3C'),
            spaceAfter=8,
            spaceBefore=0,
            bold=True
        )
        
        elements.append(Paragraph(f'【可疑时段 #{rank}】', card_title_style))
        
        # 创建卡片内容表格（用于布局，但不显示边框）
        card_data = []
        
        # 第一行：时间和可信度
        timestamp = moment.get('start_time', moment.get('timestamp', 0))
        duration = moment.get('duration', 5)
        
        # 格式化时间
        if timestamp > 1000000:
            dt = datetime.fromtimestamp(timestamp)
            start_time_str = dt.strftime('%H:%M:%S')
            end_dt = dt + timedelta(seconds=duration)
            end_time_str = end_dt.strftime('%H:%M:%S')
            time_display = f'{start_time_str} - {end_time_str}'
        else:
            minutes_start = int(timestamp // 60)
            seconds_start = int(timestamp % 60)
            end_time = timestamp + duration
            minutes_end = int(end_time // 60)
            seconds_end = int(end_time % 60)
            time_display = f'{minutes_start:02d}:{seconds_start:02d} - {minutes_end:02d}:{seconds_end:02d}'
        
        credibility = moment.get('credibility', 0)
        
        # 可信度颜色
        if credibility < 0.3:
            cred_color = '#E74C3C'  # 红色
            cred_level = '高度可疑'
        elif credibility < 0.5:
            cred_color = '#F39C12'  # 橙色
            cred_level = '可疑'
        else:
            cred_color = '#F39C12'  # 黄色
            cred_level = '轻微可疑'
        
        card_data.append([
            Paragraph(f'<b>时间：</b>{time_display} (持续{duration:.0f}秒)', self.styles['CustomBodyText']),
            Paragraph(f'<b>可信度：</b><font color="{cred_color}">{credibility:.1%}</font> ({cred_level})', 
                     self.styles['CustomBodyText'])
        ])
        
        # 第二行：当事人陈述（重点突出）
        speech_content = moment.get('speech_content', '')
        speech_emotion = moment.get('speech_emotion', '')
        
        if speech_content and speech_content != '':
            speech_display = f'<b>当事人陈述：</b>"{speech_content}"'
            if speech_emotion:
                speech_display += f' <i>(情绪：{speech_emotion})</i>'
            
            speech_para = Paragraph(speech_display, ParagraphStyle(
                name=f'Speech{rank}',
                parent=self.styles['CustomBodyText'],
                fontSize=11,
                textColor=HexColor('#1A2B5B'),
                leftIndent=10,
                rightIndent=10,
                spaceBefore=5,
                spaceAfter=5,
                leading=16
            ))
            card_data.append([speech_para, ''])
        else:
            # 检查是否是识别失败
            if speech_content and speech_content.startswith('['):
                hint_text = '<b>当事人陈述：</b><i>（语音识别失败：网络连接问题，建议安装离线识别）</i>'
            else:
                hint_text = '<b>当事人陈述：</b><i>（该时段无语音内容）</i>'
            card_data.append([Paragraph(hint_text, self.styles['CustomBodyText']), ''])
        
        # 第三行：异常指标详情
        abnormalities = {
            '眼部': moment.get('eye_abnormality', 0),
            '面部': moment.get('facial_abnormality', 0),
            '语音': moment.get('audio_abnormality', 0),
            '肢体': moment.get('body_abnormality', 0),
            '心率': moment.get('heart_abnormality', 0)
        }
        
        abnormal_details = []
        
        # 眼部异常
        if abnormalities['眼部'] > 0.3:
            blink_rate = moment.get('blink_rate', 0)
            gaze_dir = moment.get('gaze_direction', '')
            if blink_rate > 25:
                abnormal_details.append(f'眼部行为：眨眼频率过高 ({blink_rate:.1f}次/分，正常15-20)')
            elif blink_rate > 0 and blink_rate < 10:
                abnormal_details.append(f'眼部行为：眨眼频率过低 ({blink_rate:.1f}次/分，正常15-20)')
            elif gaze_dir and gaze_dir != 'center':
                abnormal_details.append(f'眼部行为：凝视方向偏向{gaze_dir}')
            else:
                abnormal_details.append(f'眼部行为：异常评分 {abnormalities["眼部"]:.2f}')
        
        # 面部异常
        if abnormalities['面部'] > 0.3:
            au4 = moment.get('au4', 0)
            au15 = moment.get('au15', 0)
            au23 = moment.get('au23', 0)
            if au4 > 0.4:
                abnormal_details.append(f'面部表情：眉头紧锁 (AU4={au4:.2f}，表示紧张或困惑)')
            if au15 > 0.3:
                abnormal_details.append(f'面部表情：嘴角下拉 (AU15={au15:.2f}，表示负面情绪)')
            if au23 > 0.3:
                abnormal_details.append(f'面部表情：嘴唇紧抿 (AU23={au23:.2f}，表示控制情绪)')
            if not (au4 > 0.4 or au15 > 0.3 or au23 > 0.3):
                abnormal_details.append(f'面部表情：异常评分 {abnormalities["面部"]:.2f}')
        
        # 语音异常
        if abnormalities['语音'] > 0.3:
            pause_count = moment.get('pause_count', 0)
            pitch_change = moment.get('pitch_change', 0)
            if pause_count > 8:
                abnormal_details.append(f'语音特征：停顿过多 ({pause_count}次/分，正常<8)')
            if abs(pitch_change) > 30:
                abnormal_details.append(f'语音特征：音调波动大 ({pitch_change:+.0f}Hz)')
            if not (pause_count > 8 or abs(pitch_change) > 30):
                abnormal_details.append(f'语音特征：异常评分 {abnormalities["语音"]:.2f}')
        
        # 肢体异常
        if abnormalities['肢体'] > 0.3:
            hand_face = moment.get('hand_to_face', 0)
            posture_change = moment.get('posture_change', 0)
            if hand_face > 0.3:
                abnormal_details.append(f'肢体语言：频繁手触面部 (评分{hand_face:.2f})')
            if posture_change > 0.5:
                abnormal_details.append(f'肢体语言：姿势变化频繁 (评分{posture_change:.2f})')
            if not (hand_face > 0.3 or posture_change > 0.5):
                abnormal_details.append(f'肢体语言：异常评分 {abnormalities["肢体"]:.2f}')
        
        # 心率异常
        if abnormalities['心率'] > 0.3:
            heart_rate = moment.get('heart_rate', 0)
            if heart_rate > 100:
                abnormal_details.append(f'心率指标：心率偏高 ({heart_rate:.0f} BPM，正常60-100)')
            elif heart_rate > 0 and heart_rate < 60:
                abnormal_details.append(f'心率指标：心率偏低 ({heart_rate:.0f} BPM，正常60-100)')
            else:
                abnormal_details.append(f'心率指标：异常评分 {abnormalities["心率"]:.2f}')
        
        if abnormal_details:
            abnormal_text = '<b>异常指标：</b><br/>' + '<br/>'.join([f'  • {detail}' for detail in abnormal_details])
        else:
            abnormal_text = '<b>异常指标：</b>综合异常'
        
        card_data.append([Paragraph(abnormal_text, self.styles['CustomBodyText']), ''])
        
        # 第四行：综合评判
        judgment_text = self._generate_moment_judgment(moment, abnormalities, credibility)
        card_data.append([Paragraph(f'<b>综合评判：</b>{judgment_text}', self.styles['CustomBodyText']), ''])
        
        # 第五行：音频片段（如果有）
        audio_file = moment.get('audio_file', '')
        if audio_file and os.path.exists(audio_file):
            audio_text = f'<b>音频片段：</b>{os.path.basename(audio_file)} (已嵌入报告)'
            card_data.append([Paragraph(audio_text, self.styles['CustomBodyText']), ''])
        
        # 创建表格（无边框，仅用于布局）
        card_table = Table(card_data, colWidths=[3.5*inch, 2.5*inch])
        card_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), self.chinese_font, 10),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('BACKGROUND', (0, 0), (-1, -1), HexColor('#F8F8F8')),
            ('BOX', (0, 0), (-1, -1), 1.5, HexColor('#CCCCCC')),
            ('SPAN', (0, 1), (1, 1)),  # 语音内容跨两列
            ('SPAN', (0, 2), (1, 2)),  # 异常指标跨两列
            ('SPAN', (0, 3), (1, 3)),  # 综合评判跨两列
        ]))
        
        # 如果有音频，添加SPAN
        if audio_file and os.path.exists(audio_file):
            card_table.setStyle(TableStyle([
                ('SPAN', (0, 4), (1, 4)),  # 音频片段跨两列
            ]))
        
        elements.append(card_table)
        
        return elements
    
    def _generate_moment_judgment(self, moment, abnormalities, credibility):
        """生成时间段的综合评判"""
        judgment_parts = []
        
        # 根据可信度给出总体评价
        if credibility < 0.3:
            judgment_parts.append('该时段表现出多项显著异常指标，高度疑似存在欺骗行为')
        elif credibility < 0.5:
            judgment_parts.append('该时段存在明显异常表现，建议重点关注')
        else:
            judgment_parts.append('该时段存在轻微异常，可能是紧张或其他因素导致')
        
        # 找出最突出的异常
        max_abnormality = max(abnormalities.values())
        max_abnormality_type = [k for k, v in abnormalities.items() if v == max_abnormality][0]
        
        if max_abnormality > 0.5:
            judgment_parts.append(f'特别是{max_abnormality_type}方面的异常最为突出')
        
        # 如果有语音内容，特别提醒
        speech_content = moment.get('speech_content', '')
        if speech_content and speech_content != '':
            judgment_parts.append('建议结合当事人陈述内容进行深入分析')
        
        return '。'.join(judgment_parts) + '。'
    
    def _generate_moment_description(self, moment, abnormalities=None):
        """
        生成时间段的异常描述（增强版 - 包含语音内容）
        
        Args:
            moment: 时间段数据
            abnormalities: 异常值字典（可选，提高效率）
        """
        if abnormalities is None:
            abnormalities = {
                '眼部': moment.get('eye_abnormality', 0),
                '面部': moment.get('facial_abnormality', 0),
                '语音': moment.get('audio_abnormality', 0),
                '肢体': moment.get('body_abnormality', 0),
                '心率': moment.get('heart_abnormality', 0)
            }
        
        descriptions = []
        
        # ===== 新增：语音内容分析 =====
        speech_content = moment.get('speech_content', '')
        speech_emotion = moment.get('speech_emotion', '')
        
        print(f"[PDF生成器] 时间段 {moment.get('start_time', 0):.1f}s: speech_content='{speech_content}', speech_emotion='{speech_emotion}'")
        
        if speech_content and speech_content not in ['', '[识别超时]', '[识别失败]', '[无法识别]', '[识别异常]', '[无法提取音频]']:
            # 添加语音内容（限制长度）
            if len(speech_content) > 30:
                speech_content = speech_content[:30] + '...'
            speech_desc = f'"{speech_content}"'
            if speech_emotion:
                speech_desc += f'({speech_emotion})'
            descriptions.append(speech_desc)
            print(f"[PDF生成器] 添加语音描述: {speech_desc}")
        elif speech_content:
            # 识别失败的情况
            descriptions.append(f'语音识别失败: {speech_content}')
            print(f"[PDF生成器] 语音识别失败: {speech_content}")
        
        # 眼部异常描述（更详细）
        eye_abn = abnormalities.get('眼部', 0)
        if eye_abn > 0.3:
            # 尝试获取更具体的眼部指标
            blink_rate = moment.get('blink_rate', 0)
            gaze_dir = moment.get('gaze_direction', '')
            
            if blink_rate > 0:
                if blink_rate > 25:
                    descriptions.append(f"眨眼过频({blink_rate:.1f}次/分)")
                elif blink_rate < 10:
                    descriptions.append(f"眨眼过少({blink_rate:.1f}次/分)")
                else:
                    descriptions.append(f"眨眼异常({eye_abn:.1f})")
            elif gaze_dir and gaze_dir != 'center':
                descriptions.append(f"凝视{gaze_dir}({eye_abn:.1f})")
            else:
                descriptions.append(f"眼部异常({eye_abn:.1f})")
        
        # 面部异常描述（更详细）
        facial_abn = abnormalities.get('面部', 0)
        if facial_abn > 0.3:
            # 尝试获取AU数据
            au4 = moment.get('au4', 0)
            au12 = moment.get('au12', 0)
            au15 = moment.get('au15', 0)
            
            if au4 > 0.4:
                descriptions.append(f"眉头紧锁AU4({au4:.1f})")
            elif au15 > 0.3:
                descriptions.append(f"嘴角下拉AU15({au15:.1f})")
            elif au12 > 0.3:
                descriptions.append(f"微笑AU12({au12:.1f})")
            else:
                descriptions.append(f"面部异常({facial_abn:.1f})")
        
        # 语音异常描述（更详细）
        audio_abn = abnormalities.get('语音', 0)
        if audio_abn > 0.3:
            pause_count = moment.get('pause_count', 0)
            pitch_change = moment.get('pitch_change', 0)
            
            if pause_count > 8:
                descriptions.append(f"停顿过多({pause_count}次)")
            elif abs(pitch_change) > 30:
                descriptions.append(f"音调波动({pitch_change:+.0f}Hz)")
            else:
                descriptions.append(f"语音异常({audio_abn:.1f})")
        
        # 肢体异常描述（更详细）
        body_abn = abnormalities.get('肢体', 0)
        if body_abn > 0.3:
            hand_face = moment.get('hand_to_face', 0)
            posture_change = moment.get('posture_change', 0)
            
            if hand_face > 0.3:
                descriptions.append(f"手触面部({hand_face:.1f})")
            elif posture_change > 0.5:
                descriptions.append(f"姿势变化({posture_change:.1f})")
            else:
                descriptions.append(f"肢体异常({body_abn:.1f})")
        
        # 心率异常描述（更详细）
        heart_abn = abnormalities.get('心率', 0)
        if heart_abn > 0.3:
            heart_rate = moment.get('heart_rate', 0)
            if heart_rate > 100:
                descriptions.append(f"心率偏高({heart_rate:.0f}BPM)")
            elif heart_rate > 0 and heart_rate < 60:
                descriptions.append(f"心率偏低({heart_rate:.0f}BPM)")
            else:
                descriptions.append(f"心率异常({heart_abn:.1f})")
        
        # 如果没有描述，返回综合异常
        if descriptions:
            return '；'.join(descriptions)
        else:
            # 计算综合异常度
            total_abn = sum(abnormalities.values())
            return f'综合异常({total_abn:.1f})'
    
    def _generate_health_risks(self, data):
        """生成健康风险检测"""
        elements = []
        
        elements.append(Paragraph('五、健康风险评估', self.styles['ResultTitle']))
        
        health_analysis = data.get('health_analysis', {})
        
        if not health_analysis:
            elements.append(Paragraph('暂无健康风险数据', self.styles['CustomBodyText']))
            return elements
        
        # 5.1 抑郁症风险
        elements.append(Paragraph('5.1 抑郁症风险评估', self.styles['SectionTitle']))
        
        depression = health_analysis.get('depression_risk', {})
        depression_risk = depression.get('risk_percentage', 0)
        depression_level = depression.get('risk_level', '未知')
        depression_indicators = depression.get('key_indicators', [])
        
        # 风险等级颜色
        if depression_level == '高风险':
            risk_color = HexColor('#E74C3C')
        elif depression_level == '中风险':
            risk_color = HexColor('#F39C12')
        elif depression_level == '低风险':
            risk_color = HexColor('#F39C12')
        else:
            risk_color = HexColor('#2ECC71')
        
        depression_text = f"""
        <b>风险等级：</b><font color="{risk_color.hexval()}">{depression_level}</font><br/>
        <b>风险概率：</b>{depression_risk:.1f}%<br/>
        <b>关键指标：</b>{'; '.join(depression_indicators) if depression_indicators else '暂无'}
        """
        
        elements.append(Paragraph(depression_text, self.styles['CustomBodyText']))
        elements.append(Spacer(1, 0.05*inch))
        
        # 学术依据
        depression_academic = f"""
        根据Porter & Ten Brinke{self.add_citation('porter2008')}和Mann等人{self.add_citation('mann2002')}的研究，
        眨眼频率降低、凝视方向异常、面部表情缺乏等可能是抑郁症的早期征兆。
        本系统综合了眼部行为、面部表情和语音特征等多个维度进行评估。
        """
        elements.append(Paragraph(depression_academic, self.styles['Academic']))
        elements.append(Spacer(1, 0.1*inch))
        
        # 5.2 猝死风险
        elements.append(Paragraph('5.2 心血管健康风险评估', self.styles['SectionTitle']))
        
        sudden_death = health_analysis.get('sudden_death_risk', {})
        sudden_death_risk = sudden_death.get('risk_percentage', 0)
        sudden_death_level = sudden_death.get('risk_level', '未知')
        sudden_death_indicators = sudden_death.get('key_indicators', [])
        
        # 风险等级颜色
        if sudden_death_level == '高风险':
            risk_color = HexColor('#E74C3C')
        elif sudden_death_level == '中风险':
            risk_color = HexColor('#F39C12')
        elif sudden_death_level == '低风险':
            risk_color = HexColor('#F39C12')
        else:
            risk_color = HexColor('#2ECC71')
        
        sudden_death_text = f"""
        <b>风险等级：</b><font color="{risk_color.hexval()}">{sudden_death_level}</font><br/>
        <b>风险概率：</b>{sudden_death_risk:.1f}%<br/>
        <b>关键指标：</b>{'; '.join(sudden_death_indicators) if sudden_death_indicators else '暂无'}
        """
        
        elements.append(Paragraph(sudden_death_text, self.styles['CustomBodyText']))
        elements.append(Spacer(1, 0.05*inch))
        
        # 学术依据
        sudden_death_academic = f"""
        通过rPPG技术{self.add_citation('verkruysse2008')}{self.add_citation('poh2010')}检测到的心率异常、
        心率变异性（HRV）降低等指标可能提示心血管系统压力。虽然本系统不能替代医学诊断，
        但可作为早期预警信号，建议风险较高者进行专业医学检查。
        """
        elements.append(Paragraph(sudden_death_academic, self.styles['Academic']))
        elements.append(Spacer(1, 0.1*inch))
        
        # 5.3 总体建议
        elements.append(Paragraph('5.3 健康建议', self.styles['SectionTitle']))
        
        suggestions = self._generate_health_suggestions(depression_level, sudden_death_level)
        
        for suggestion in suggestions:
            elements.append(Paragraph(f'• {suggestion}', self.styles['CustomBodyText']))
        
        elements.append(Spacer(1, 0.1*inch))
        
        # 免责声明
        disclaimer = Paragraph(
            '<b>免责声明：</b>本健康风险评估仅供参考，不能替代专业医学诊断。'
            '如有健康问题，请及时咨询专业医生。',
            ParagraphStyle(
                name='Disclaimer',
                parent=self.styles['CustomBodyText'],
                fontSize=9,
                textColor=HexColor('#E74C3C'),
                leftIndent=10,
                rightIndent=10,
                spaceBefore=10,
                spaceAfter=10
            )
        )
        elements.append(disclaimer)
        
        return elements
    
    def _generate_health_suggestions(self, depression_level, sudden_death_level):
        """生成健康建议"""
        suggestions = []
        
        if depression_level in ['高风险', '中风险']:
            suggestions.append('建议进行心理健康评估，必要时寻求心理咨询')
            suggestions.append('保持规律作息，确保充足睡眠（每天7-8小时）')
            suggestions.append('增加社交活动，避免长时间独处')
        
        if sudden_death_level in ['高风险', '中风险']:
            suggestions.append('建议进行心血管系统检查（心电图、血压等）')
            suggestions.append('注意劳逸结合，避免过度劳累和精神压力')
            suggestions.append('保持健康饮食和适度运动习惯')
        
        if depression_level == '正常' and sudden_death_level == '正常':
            suggestions.append('当前健康状态良好，建议继续保持')
            suggestions.append('定期进行身心健康检查')
            suggestions.append('保持积极乐观的心态')
        
        return suggestions


# 测试代码
if __name__ == '__main__':
    generator = PracticalPDFGenerator()
    
    # 测试数据
    test_data = {
        'judgment_result': {
            'credibility_score': 0.45,
            'judgment_label': '存在欺骗迹象',
            'confidence': 0.72
        },
        'eye_metrics': {
            'blink_rate': 28.5,
            'blink_count': 142,
            'gaze_direction': 'left',
            'pupil_diameter': 4.2,
            'pupil_change': 15.3,
            'abnormality_score': 0.68
        },
        'facial_metrics': {
            'action_units': {'AU4': 0.65, 'AU12': 0.12, 'AU14': 0.58},
            'head_pose': {'pitch': 8.5, 'yaw': -12.3, 'roll': 2.1},
            'nod_frequency': 3.2,
            'abnormality_score': 0.55
        },
        'audio_metrics': {
            'pitch': {'current_pitch': 145.3, 'pitch_change': 28.7},
            'pause': {'pause_count': 12, 'avg_pause_duration': 1.8},
            'energy': 0.42,
            'abnormality_score': 0.61
        },
        'body_metrics': {
            'posture_change': 0.48,
            'arm_activity': 0.55,
            'hand_to_face': 0.42,
            'shoulder_tension': 0.62,
            'body_asymmetry': 0.35,
            'barrier_gestures': 0.38,
            'abnormality_score': 0.52
        },
        'heart_metrics': {
            'heart_rate': 92,
            'avg_heart_rate': 88,
            'hrv': 18.5,
            'confidence': 0.68,
            'abnormality_score': 0.45
        },
        'timeline_analysis': [],
        'health_analysis': {
            'depression_risk': {
                'risk_percentage': 35.2,
                'risk_level': '低风险',
                'key_indicators': ['眨眼频率异常', '凝视方向偏移']
            },
            'sudden_death_risk': {
                'risk_percentage': 28.5,
                'risk_level': '低风险',
                'key_indicators': ['心率偏高', 'HRV偏低']
            }
        }
    }
    
    generator.generate_report(test_data, 'test_practical_report.pdf')
    print("测试报告已生成：test_practical_report.pdf")

