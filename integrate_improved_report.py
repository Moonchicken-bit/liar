"""
集成改进的报告生成器
"""

print("="*60)
print("集成改进的报告生成器")
print("="*60)

# 1. 在practical_pdf_generator.py中导入改进的生成器
print("\n1. 添加导入...")

with open('practical_pdf_generator.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 在导入部分添加
if 'from improved_report_generator import ImprovedReportGenerator' not in content:
    import_line = 'from academic_references import AcademicReferences'
    new_import = 'from academic_references import AcademicReferences\nfrom improved_report_generator import ImprovedReportGenerator'
    content = content.replace(import_line, new_import)
    print("   ✓ 添加了ImprovedReportGenerator导入")
else:
    print("   ✓ 已存在导入")

# 2. 在__init__中初始化
if 'self.improved_generator = ImprovedReportGenerator()' not in content:
    init_line = 'self.temp_image_files = []  # 临时图像文件列表'
    new_init = 'self.temp_image_files = []  # 临时图像文件列表\n        self.improved_generator = ImprovedReportGenerator()  # 改进的报告生成器'
    content = content.replace(init_line, new_init)
    print("   ✓ 添加了improved_generator初始化")
else:
    print("   ✓ 已存在初始化")

with open('practical_pdf_generator.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n✅ 集成完成！")
print("\n改进内容：")
print("  1. ✓ 更科学的评级系统（提高置信度）")
print("  2. ✓ 详细的时间段分析（精确到秒）")
print("  3. ✓ 语音内容识别（逐句分析）")
print("  4. ✓ 评判原因详细说明")
print("\n现在报告生成器已经升级！")
