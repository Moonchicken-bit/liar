"""
快速集成新功能到GUI
自动添加实时提醒和逐句分析功能
"""

def integrate_features():
    """集成新功能"""
    
    print("开始集成新功能到GUI...")
    
    # 读取gui.py
    with open('gui.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 1. 在导入部分添加新模块
    print("\n1. 添加新模块导入...")
    import_index = None
    for i, line in enumerate(lines):
        if 'from video_pdf_generator import VideoPDFGenerator' in line:
            import_index = i + 1
            break
    
    if import_index:
        new_imports = [
            'from realtime_alert_system import RealtimeAlertSystem\n',
            'from sentence_analyzer import SentenceAnalyzer\n'
        ]
        
        # 检查是否已经导入
        already_imported = False
        for imp in new_imports:
            if imp in lines:
                already_imported = True
                break
        
        if not already_imported:
            for imp in new_imports:
                lines.insert(import_index, imp)
                import_index += 1
            print("   ✓ 已添加模块导入")
        else:
            print("   ✓ 模块已导入，跳过")
    
    # 2. 在__init__方法中初始化新系统
    print("\n2. 初始化新系统...")
    init_index = None
    for i, line in enumerate(lines):
        if 'self.frame_count = 0' in line:
            init_index = i + 1
            break
    
    if init_index:
        new_inits = [
            '        \n',
            '        # 实时异常提醒系统\n',
            '        self.alert_system = RealtimeAlertSystem()\n',
            '        self.alert_system.alert_signal.connect(self.on_alert)\n',
            '        \n',
            '        # 逐句语音分析系统\n',
            '        self.sentence_analyzer = SentenceAnalyzer()\n'
        ]
        
        # 检查是否已经初始化
        already_init = False
        for init_line in new_inits:
            if init_line.strip() in [l.strip() for l in lines]:
                already_init = True
                break
        
        if not already_init:
            for init_line in new_inits:
                lines.insert(init_index, init_line)
                init_index += 1
            print("   ✓ 已添加系统初始化")
        else:
            print("   ✓ 系统已初始化，跳过")
    
    # 3. 在analyze_current_frame方法中添加调用
    print("\n3. 添加功能调用...")
    analyze_index = None
    for i, line in enumerate(lines):
        if '# 缓存数据供图表更新使用' in line:
            analyze_index = i
            break
    
    if analyze_index:
        new_calls = [
            '            \n',
            '            # 实时异常检测和提醒\n',
            '            self.alert_system.check_and_alert({\n',
            '                \'eye\': eye_metrics,\n',
            '                \'audio\': audio_metrics_full,\n',
            '                \'facial\': facial_metrics,\n',
            '                \'body\': body_metrics\n',
            '            })\n',
            '            \n',
            '            # 逐句语音分析\n',
            '            current_time = time.time()\n',
            '            self.sentence_analyzer.update(audio_metrics_full, facial_metrics, current_time)\n',
            '            \n'
        ]
        
        # 检查是否已经添加
        already_added = False
        for call_line in new_calls:
            if call_line.strip() in [l.strip() for l in lines]:
                already_added = True
                break
        
        if not already_added:
            for call_line in new_calls:
                lines.insert(analyze_index, call_line)
                analyze_index += 1
            print("   ✓ 已添加功能调用")
        else:
            print("   ✓ 功能调用已存在，跳过")
    
    # 4. 添加提醒处理方法
    print("\n4. 添加提醒处理方法...")
    method_exists = False
    for line in lines:
        if 'def on_alert(self' in line:
            method_exists = True
            break
    
    if not method_exists:
        # 在文件末尾添加方法
        new_method = [
            '    \n',
            '    def on_alert(self, timestamp, alert_type, severity):\n',
            '        """\n',
            '        处理实时异常提醒\n',
            '        \n',
            '        Args:\n',
            '            timestamp: 时间戳\n',
            '            alert_type: 提醒类型\n',
            '            severity: 严重程度\n',
            '        """\n',
            '        # 在状态栏显示提醒\n',
            '        severity_symbol = {\'高\': \'🔴\', \'中\': \'🟡\', \'低\': \'🟢\'}.get(severity, \'⚪\')\n',
            '        message = f\'{severity_symbol} [{timestamp}] {alert_type}\'\n',
            '        self.statusBar.showMessage(message, 5000)  # 显示5秒\n',
            '        \n',
            '        # 打印到控制台\n',
            '        print(f\'[实时提醒] {message}\')\n',
            '    \n'
        ]
        
        # 找到类定义的结束位置
        for i in range(len(lines) - 1, -1, -1):
            if lines[i].strip() and not lines[i].strip().startswith('#'):
                lines.extend(new_method)
                break
        
        print("   ✓ 已添加提醒处理方法")
    else:
        print("   ✓ 提醒处理方法已存在，跳过")
    
    # 5. 在reset_system方法中添加重置调用
    print("\n5. 添加重置调用...")
    reset_index = None
    for i, line in enumerate(lines):
        if 'self.judgment_model.reset()' in line:
            reset_index = i + 1
            break
    
    if reset_index:
        new_resets = [
            '        if hasattr(self, \'alert_system\'):\n',
            '            self.alert_system.clear_history()\n',
            '        if hasattr(self, \'sentence_analyzer\'):\n',
            '            self.sentence_analyzer.reset()\n'
        ]
        
        # 检查是否已经添加
        already_added = False
        for reset_line in new_resets:
            if reset_line.strip() in [l.strip() for l in lines]:
                already_added = True
                break
        
        if not already_added:
            for reset_line in new_resets:
                lines.insert(reset_index, reset_line)
                reset_index += 1
            print("   ✓ 已添加重置调用")
        else:
            print("   ✓ 重置调用已存在，跳过")
    
    # 6. 在generate_report方法中添加数据获取
    print("\n6. 添加报告数据获取...")
    report_index = None
    for i, line in enumerate(lines):
        if '# 准备报告数据' in line:
            report_index = i + 1
            break
    
    if report_index:
        new_data = [
            '            \n',
            '            # 获取实时提醒历史\n',
            '            alert_history = []\n',
            '            if hasattr(self, \'alert_system\'):\n',
            '                alert_history = self.alert_system.get_alert_history()\n',
            '            \n',
            '            # 获取逐句分析数据\n',
            '            sentences = []\n',
            '            emotion_stats = {}\n',
            '            if hasattr(self, \'sentence_analyzer\'):\n',
            '                sentences = self.sentence_analyzer.get_all_sentences()\n',
            '                emotion_stats = self.sentence_analyzer.get_emotion_statistics()\n',
            '            \n'
        ]
        
        # 检查是否已经添加
        already_added = False
        for data_line in new_data:
            if data_line.strip() in [l.strip() for l in lines]:
                already_added = True
                break
        
        if not already_added:
            for data_line in new_data:
                lines.insert(report_index, data_line)
                report_index += 1
            print("   ✓ 已添加报告数据获取")
        else:
            print("   ✓ 报告数据获取已存在，跳过")
    
    # 写回文件
    with open('gui.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print("\n✅ 新功能集成完成！")
    print("\n集成内容：")
    print("  1. ✓ 实时异常提醒系统")
    print("  2. ✓ 逐句语音分析系统")
    print("  3. ✓ 提醒处理方法")
    print("  4. ✓ 重置功能")
    print("  5. ✓ 报告数据获取")
    print("\n现在可以运行系统，新功能已激活！")
    print("运行命令: python main.py")

if __name__ == '__main__':
    integrate_features()
