"""
视频分析PDF报告生成器
专门用于视频文件分析的报告，与实时分析报告分开
"""

import os
import time
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import HexColor, black, white, red, green, orange, yellow
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import tempfile

from academic_references import AcademicReferences


class VideoPDFGenerator:
    """视频分析PDF报告生成器"""
    
    def __init__(self):
        """初始化生成器"""
        self.setup_styles()
        self.references_used = []  # 记录使用的文献
        self.temp_image_files = []  # 临时图像文件列表
        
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
        
        # 主标题样式
        self.styles.add(ParagraphStyle(
            name='MainTitle',
            parent=self.styles['Heading1'],
            fontName=self.chinese_font,
            fontSize=24,
            textColor=HexColor('#1A2B5B'),
            spaceAfter=25,
            spaceBefore=10,
            alignment=TA_CENTER,
            bold=True,
            leading=32
        ))
        
        # 结果标题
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
        
        # 章节标题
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
        
        # 正文样式
        self.styles.add(ParagraphStyle(
            name='CustomBodyText',
            parent=self.styles['Normal'],
            fontName=self.chinese_font,
            fontSize=10,
            leading=15,
            alignment=TA_LEFT,
            spaceAfter=8
        ))
        
        # 学术引用样式
        self.styles.add(ParagraphStyle(
            name='Academic',
            parent=self.styles['Normal'],
            fontName=self.chinese_font,
            fontSize=9,
            leading=14,
            textColor=HexColor('#555555'),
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
    
    def generate_report(self, data, output_path, video_info):
        """
        生成视频分析报告
        
        Args:
            data: 分析数据
            output_path: 输出路径
            video_info: 视频信息 {'path': str, 'duration': float, 'fps': float}
            
        Returns:
            bool: 生成成功返回True
        """
        try:
            print(f"[视频PDF] 开始生成报告，目标路径: {output_path}")
            
            # 重置引用文献列表
            self.references_used = []
            
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=50,
                leftMargin=50,
                topMargin=50,
                bottomMargin=50
            )
            
            story = []
            
            # 1. 标题页
            story.extend(self._generate_title_page(data, video_info))
            story.append(Spacer(1, 0.3*inch))
            
            # 2. 视频信息
            story.extend(self._generate_video_info(video_info))
            story.append(Spacer(1, 0.2*inch))
            
            # 3. 研判结果
            story.extend(self._generate_judgment_result(data))
            story.append(Spacer(1, 0.2*inch))
            
            # 4. 各模块检测数据
            story.extend(self._generate_module_data(data))
            story.append(PageBreak())
            
            # 5. 判断依据
            story.extend(self._generate_academic_basis(data))
            story.append(PageBreak())
            
            # 6. 前10个最可疑时间段（视频时间）
            story.extend(self._generate_suspicious_moments_video(data, video_info))
            story.append(Spacer(1, 0.2*inch))
            
            # 7. 健康风险检测
            story.extend(self._generate_health_risks(data))
            
            # 生成PDF
            print(f"[视频PDF] 构建PDF文档，内容元素数: {len(story)}")
            doc.build(story)
            
            # 验证文件是否生成
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                print(f"[视频PDF] 生成成功！文件大小: {file_size} 字节")
                self._cleanup_temp_files()
                return True
            else:
                print("[视频PDF] 错误: 文件未生成")
                self._cleanup_temp_files()
                return False
                
        except Exception as e:
            print(f"[视频PDF] 生成失败，异常: {e}")
            import traceback
            traceback.print_exc()
            self._cleanup_temp_files()
            return False
    
    def _generate_title_page(self, data, video_info):
        """生成标题页"""
        elements = []
        
        elements.append(Spacer(1, 0.3*inch))
        
        # 主标题
        title = Paragraph(
            '"AI心鉴"视频分析报告',
            self.styles['MainTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.1*inch))
        
        # 报告信息
        report_time = datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')
        info_data = [
            ['报告编号:', f'VideoReport_{int(time.time())}'],
            ['生成时间:', report_time],
            ['系统版本:', 'AI心鉴 v2.0 (视频分析模式)']
        ]
        
        info_table = Table(info_data, colWidths=[1.8*inch, 4.2*inch])
        info_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), self.chinese_font, 11),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('TEXTCOLOR', (0, 0), (0, -1), HexColor('#666666')),
            ('TEXTCOLOR', (1, 0), (1, -1), HexColor('#1A2B5B')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (1, 0), (1, -1), 12),
        ]))
        elements.append(info_table)
        
        return elements
    
    def _generate_video_info(self, video_info):
        """生成视频信息"""
        elements = []
        
        elements.append(Paragraph('视频文件信息', self.styles['SectionTitle']))
        
        # 视频信息表格
        video_data = [
            ['项目', '信息'],
            ['视频文件', os.path.basename(video_info.get('path', '未知'))],
            ['视频时长', f"{video_info.get('duration', 0):.2f} 秒 ({int(video_info.get('duration', 0)//60)}分{int(video_info.get('duration', 0)%60)}秒)"],
            ['视频帧率', f"{video_info.get('fps', 0):.2f} FPS"],
            ['分析帧数', f"{video_info.get('total_frames', 0)} 帧"]
        ]
        
        video_table = Table(video_data, colWidths=[2.0*inch, 4.0*inch])
        video_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), self.chinese_font, 10),
            ('FONTNAME', (0, 0), (-1, 0), self.chinese_font),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2A3B6B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#CCCCCC')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#F8F8F8')]),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(video_table)
        
        return elements
    
    def _generate_judgment_result(self, data):
        """生成研判结果（与实时报告相同）"""
        elements = []
        
        elements.append(Paragraph('一、研判结果', self.styles['ResultTitle']))
        elements.append(Spacer(1, 0.2*inch))
        
        judgment = data.get('judgment_result', {})
        credibility = judgment.get('credibility_score', 0)
        judgment_label = judgment.get('judgment_label', '未知')
        confidence = judgment.get('confidence', 0)
        
        # 根据可信度设置颜色
        if credibility >= 0.7:
            result_color = HexColor('#2ECC71')
            result_text = '✓ 可信'
        elif credibility >= 0.4:
            result_color = HexColor('#F39C12')
            result_text = '△ 存疑'
        else:
            result_color = HexColor('#E74C3C')
            result_text = '✗ 不可信'
        
        # 大号结果显示
        result_style = ParagraphStyle(
            name='BigResult',
            parent=self.styles['Normal'],
            fontName=self.chinese_font,
            fontSize=40,
            textColor=result_color,
            alignment=TA_CENTER,
            spaceAfter=20,
            spaceBefore=15,
            bold=True
        )
        
        elements.append(Paragraph(result_text, result_style))
        elements.append(Spacer(1, 0.25*inch))
        
        # 详细评分表
        score_data = [
            ['评估项目', '数值', '评级'],
            ['可信度评分', f'{credibility:.1%}', self._get_rating(credibility)],
            ['判断结论', judgment_label, ''],
            ['系统置信度', f'{confidence:.1%}', self._get_rating(confidence)]
        ]
        
        score_table = Table(score_data, colWidths=[1.8*inch, 2.0*inch, 1.2*inch])
        score_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), self.chinese_font, 11),
            ('FONTNAME', (0, 0), (-1, 0), self.chinese_font),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1A2B5B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1.5, HexColor('#CCCCCC')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#F8F8F8')]),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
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
    
    def _generate_module_data(self, data):
        """生成各模块检测数据（与practical_pdf_generator相同，这里简化）"""
        elements = []
        
        elements.append(Paragraph('二、各模块检测数据', self.styles['ResultTitle']))
        
        # 眼部、面部、语音、肢体、心率等模块数据
        # 这里使用与practical_pdf_generator相同的实现
        # 为简洁起见，这里只显示关键部分
        
        # 从practical_pdf_generator导入并复用
        from practical_pdf_generator import PracticalPDFGenerator
        temp_gen = PracticalPDFGenerator()
        module_elements = temp_gen._generate_module_data(data)
        elements.extend(module_elements)
        
        return elements
    
    def _generate_academic_basis(self, data):
        """生成学术依据（与practical_pdf_generator相同）"""
        elements = []
        
        from practical_pdf_generator import PracticalPDFGenerator
        temp_gen = PracticalPDFGenerator()
        temp_gen.references_used = self.references_used
        temp_gen.add_citation = self.add_citation
        academic_elements = temp_gen._generate_academic_basis(data)
        self.references_used = temp_gen.references_used
        elements.extend(academic_elements)
        
        return elements
    
    def _generate_suspicious_moments_video(self, data, video_info):
        """生成可疑时间段（视频时间格式）"""
        elements = []
        
        elements.append(Paragraph('四、前10个最可疑时间段（视频时间）', self.styles['ResultTitle']))
        
        # 从timeline_analysis中提取可疑时间段
        timeline_analysis = data.get('timeline_analysis', [])
        
        if not timeline_analysis or len(timeline_analysis) == 0:
            elements.append(Paragraph('暂无时间线分析数据', 
                                     self.styles['CustomBodyText']))
            return elements
        
        # 过滤并排序
        valid_timeline = [item for item in timeline_analysis if isinstance(item, dict)]
        
        if not valid_timeline:
            elements.append(Paragraph('暂无有效时间线分析数据', 
                                     self.styles['CustomBodyText']))
            return elements
        
        # 按可信度排序
        suspicious_moments = sorted(valid_timeline, 
                                   key=lambda x: x.get('credibility', 1.0))[:10]
        
        # 创建表格
        moment_data = [['排名', '视频时间', '可信度', '主要异常指标', '异常描述']]
        
        for idx, moment in enumerate(suspicious_moments, 1):
            # 获取时间戳（秒）
            timestamp = moment.get('start_time', moment.get('timestamp', 0))
            duration = moment.get('duration', 5)
            
            # 格式化为视频时间 MM:SS-MM:SS
            start_min = int(timestamp // 60)
            start_sec = int(timestamp % 60)
            end_timestamp = timestamp + duration
            end_min = int(end_timestamp // 60)
            end_sec = int(end_timestamp % 60)
            
            time_str = f'{start_min:02d}:{start_sec:02d}-{end_min:02d}:{end_sec:02d}'
            
            credibility = moment.get('credibility', 0)
            credibility_str = f'{credibility:.1%}'
            
            # 找出最异常的指标
            abnormalities = {
                '眼部': moment.get('eye_abnormality', 0),
                '面部': moment.get('facial_abnormality', 0),
                '语音': moment.get('audio_abnormality', 0),
                '肢体': moment.get('body_abnormality', 0),
                '心率': moment.get('heart_abnormality', 0)
            }
            
            abnormal_indicators = [name for name, value in abnormalities.items() if value > 0.3]
            if not abnormal_indicators:
                sorted_abnormalities = sorted(abnormalities.items(), key=lambda x: x[1], reverse=True)
                abnormal_indicators = [name for name, value in sorted_abnormalities[:2] if value > 0]
            
            indicators_str = '、'.join(abnormal_indicators) if abnormal_indicators else '综合异常'
            
            # 生成异常描述
            description = self._generate_moment_description(moment, abnormalities)
            
            moment_data.append([
                str(idx),
                time_str,
                credibility_str,
                indicators_str,
                description
            ])
        
        # 创建表格
        moment_table = Table(moment_data, colWidths=[0.5*inch, 1.3*inch, 0.9*inch, 1.3*inch, 2.0*inch])
        moment_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), self.chinese_font, 9),
            ('FONT', (1, 1), (1, -1), 'Helvetica', 9),  # 时间列使用英文数字字体
            ('FONTNAME', (0, 0), (-1, 0), self.chinese_font),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#E74C3C')),
            ('TEXTCOLOR', (0, 0), (-1, 0), white),
            ('ALIGN', (0, 0), (2, -1), 'CENTER'),
            ('ALIGN', (3, 0), (4, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#CCCCCC')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, HexColor('#FFF5F5')]),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 5),
            ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(moment_table)
        
        elements.append(Spacer(1, 0.1*inch))
        
        # 添加说明
        note = Paragraph(
            '<i>注：时间格式为视频时间MM:SS-MM:SS，表示该异常时间段在视频中的起止时间。可信度越低表示该时段越可疑。</i>',
            ParagraphStyle(
                name='Note',
                parent=self.styles['CustomBodyText'],
                fontSize=9,
                textColor=HexColor('#666666'),
                alignment=TA_LEFT
            )
        )
        elements.append(note)
        
        return elements
    
    def _generate_moment_description(self, moment, abnormalities=None):
        """生成时间段的异常描述"""
        if abnormalities is None:
            abnormalities = {
                '眼部': moment.get('eye_abnormality', 0),
                '面部': moment.get('facial_abnormality', 0),
                '语音': moment.get('audio_abnormality', 0),
                '肢体': moment.get('body_abnormality', 0),
                '心率': moment.get('heart_abnormality', 0)
            }
        
        descriptions = []
        
        # 眼部异常
        if abnormalities.get('眼部', 0) > 0.3:
            blink_rate = moment.get('blink_rate', 0)
            if blink_rate > 25:
                descriptions.append(f"眨眼过频({blink_rate:.1f}次/分)")
            elif blink_rate > 0:
                descriptions.append(f"眨眼异常({blink_rate:.1f}次/分)")
        
        # 面部异常
        if abnormalities.get('面部', 0) > 0.3:
            au4 = moment.get('au4', 0)
            if au4 > 0.4:
                descriptions.append(f"眉头紧锁({au4:.1f})")
        
        # 语音异常
        if abnormalities.get('语音', 0) > 0.3:
            pause_count = moment.get('pause_count', 0)
            if pause_count > 8:
                descriptions.append(f"停顿过多({pause_count}次)")
        
        # 肢体异常
        if abnormalities.get('肢体', 0) > 0.3:
            hand_face = moment.get('hand_to_face', 0)
            if hand_face > 0.3:
                descriptions.append(f"手触面部({hand_face:.1f})")
        
        # 心率异常
        if abnormalities.get('心率', 0) > 0.3:
            heart_rate = moment.get('heart_rate', 0)
            if heart_rate > 100:
                descriptions.append(f"心率偏高({heart_rate:.0f}BPM)")
        
        return '；'.join(descriptions) if descriptions else '综合异常'
    
    def _generate_health_risks(self, data):
        """生成健康风险评估（与practical_pdf_generator相同）"""
        elements = []
        
        from practical_pdf_generator import PracticalPDFGenerator
        temp_gen = PracticalPDFGenerator()
        temp_gen.references_used = self.references_used
        temp_gen.add_citation = self.add_citation
        health_elements = temp_gen._generate_health_risks(data)
        self.references_used = temp_gen.references_used
        elements.extend(health_elements)
        
        return elements
    
    def _cleanup_temp_files(self):
        """清理临时文件"""
        for file_path in self.temp_image_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
        self.temp_image_files = []


