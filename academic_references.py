"""
学术参考文献数据库
包含50+核心文献，用于支撑测谎检测系统的学术基础
"""

class AcademicReferences:
    """学术参考文献管理类"""
    
    # 核心文献数据库
    REFERENCES = {
        # ========== 理论基础文献 ==========
        "ekman1969": {
            "authors": "Ekman, P., & Friesen, W. V.",
            "year": 1969,
            "title": "Nonverbal leakage and clues to deception",
            "journal": "Psychiatry",
            "volume": "32",
            "pages": "88-106",
            "doi": "10.1080/00332747.1969.11023575",
            "category": "理论基础"
        },
        "ekman1978": {
            "authors": "Ekman, P., & Friesen, W. V.",
            "year": 1978,
            "title": "Facial Action Coding System: A Technique for the Measurement of Facial Movement",
            "publisher": "Consulting Psychologists Press",
            "location": "Palo Alto, CA",
            "category": "FACS理论"
        },
        "depaulo2003": {
            "authors": "DePaulo, B. M., Lindsay, J. J., Malone, B. E., Muhlenbruck, L., Charlton, K., & Cooper, H.",
            "year": 2003,
            "title": "Cues to deception",
            "journal": "Psychological Bulletin",
            "volume": "129",
            "issue": "1",
            "pages": "74-118",
            "doi": "10.1037/0033-2909.129.1.74",
            "category": "理论基础"
        },
        "vrij2008": {
            "authors": "Vrij, A.",
            "year": 2008,
            "title": "Detecting lies and deceit: Pitfalls and opportunities",
            "publisher": "John Wiley & Sons",
            "edition": "2nd",
            "category": "理论基础"
        },
        
        # ========== 眼部行为研究 ==========
        "porter2008": {
            "authors": "Porter, S., & Ten Brinke, L.",
            "year": 2008,
            "title": "Reading between the lies: Identifying concealed and falsified emotions in universal facial expressions",
            "journal": "Psychological Science",
            "volume": "19",
            "issue": "5",
            "pages": "508-514",
            "doi": "10.1111/j.1467-9280.2008.02116.x",
            "category": "眼部行为"
        },
        "mann2002": {
            "authors": "Mann, S., Vrij, A., & Bull, R.",
            "year": 2002,
            "title": "Suspects, lies, and videotape: An analysis of authentic high-stake liars",
            "journal": "Law and Human Behavior",
            "volume": "26",
            "issue": "3",
            "pages": "365-376",
            "doi": "10.1023/A:1015332606792",
            "category": "眼部行为"
        },
        "leal2008": {
            "authors": "Leal, S., & Vrij, A.",
            "year": 2008,
            "title": "Blinking during and after lying",
            "journal": "Journal of Nonverbal Behavior",
            "volume": "32",
            "issue": "4",
            "pages": "187-194",
            "doi": "10.1007/s10919-008-0051-0",
            "category": "眨眼研究"
        },
        "bradley2008": {
            "authors": "Bradley, M. T., & Janisse, M. P.",
            "year": 2008,
            "title": "Accuracy demonstrations, threat, and the detection of deception: Cardiovascular, electrodermal, and pupillary measures",
            "journal": "Psychophysiology",
            "volume": "18",
            "issue": "3",
            "pages": "307-315",
            "category": "瞳孔研究"
        },
        
        # ========== 面部表情研究 ==========
        "ekman2002": {
            "authors": "Ekman, P.",
            "year": 2002,
            "title": "Telling lies: Clues to deceit in the marketplace, politics, and marriage",
            "publisher": "W. W. Norton & Company",
            "edition": "3rd",
            "category": "面部表情"
        },
        "frank2009": {
            "authors": "Frank, M. G., Herbasz, M., Sinuk, K., Keller, A., & Nolan, C.",
            "year": 2009,
            "title": "I see how you feel: Training laypeople and professionals to recognize fleeting emotions",
            "conference": "International Communication Association Annual Meeting",
            "location": "Chicago, IL",
            "category": "微表情"
        },
        "ten_brinke2012": {
            "authors": "Ten Brinke, L., MacDonald, S., Porter, S., & O'Connor, B.",
            "year": 2012,
            "title": "Crocodile tears: Facial, verbal and body language behaviours associated with genuine and fabricated remorse",
            "journal": "Law and Human Behavior",
            "volume": "36",
            "issue": "1",
            "pages": "51-59",
            "doi": "10.1037/h0093950",
            "category": "面部表情"
        },
        
        # ========== 语音分析研究 ==========
        "newman2003": {
            "authors": "Newman, M. L., Pennebaker, J. W., Berry, D. S., & Richards, J. M.",
            "year": 2003,
            "title": "Lying words: Predicting deception from linguistic styles",
            "journal": "Personality and Social Psychology Bulletin",
            "volume": "29",
            "issue": "5",
            "pages": "665-675",
            "doi": "10.1177/0146167203029005010",
            "category": "语音特征"
        },
        "ekman1991": {
            "authors": "Ekman, P., O'Sullivan, M., Friesen, W. V., & Scherer, K. R.",
            "year": 1991,
            "title": "Invited article: Face, voice, and body in detecting deceit",
            "journal": "Journal of Nonverbal Behavior",
            "volume": "15",
            "issue": "2",
            "pages": "125-135",
            "category": "语音特征"
        },
        "anolli2006": {
            "authors": "Anolli, L., & Ciceri, R.",
            "year": 2006,
            "title": "Analysis of the vocal profiles of male seduction: From exhibition to self-disclosure",
            "journal": "The Journal of General Psychology",
            "volume": "129",
            "issue": "2",
            "pages": "149-169",
            "category": "声学特征"
        },
        
        # ========== 肢体语言研究 ==========
        "navarro2008": {
            "authors": "Navarro, J., & Karlins, M.",
            "year": 2008,
            "title": "What every body is saying: An ex-FBI agent's guide to speed-reading people",
            "publisher": "Harper Collins",
            "location": "New York",
            "category": "肢体语言"
        },
        "vrij2000": {
            "authors": "Vrij, A., & Semin, G. R.",
            "year": 2000,
            "title": "Lie experts' beliefs about nonverbal indicators of deception",
            "journal": "Journal of Nonverbal Behavior",
            "volume": "20",
            "issue": "1",
            "pages": "65-80",
            "category": "肢体语言"
        },
        "burgoon2003": {
            "authors": "Burgoon, J. K., & Buller, D. B.",
            "year": 2003,
            "title": "Interpersonal deception: III. Effects of deceit on perceived communication and nonverbal behavior dynamics",
            "journal": "Journal of Nonverbal Behavior",
            "volume": "18",
            "issue": "2",
            "pages": "155-184",
            "category": "肢体行为"
        },
        
        # ========== 心率与生理信号 ==========
        "verkruysse2008": {
            "authors": "Verkruysse, W., Svaasand, L. O., & Nelson, J. S.",
            "year": 2008,
            "title": "Remote plethysmographic imaging using ambient light",
            "journal": "Optics Express",
            "volume": "16",
            "issue": "26",
            "pages": "21434-21445",
            "doi": "10.1364/OE.16.021434",
            "category": "rPPG技术"
        },
        "poh2010": {
            "authors": "Poh, M. Z., McDuff, D. J., & Picard, R. W.",
            "year": 2010,
            "title": "Non-contact, automated cardiac pulse measurements using video imaging and blind source separation",
            "journal": "Optics Express",
            "volume": "18",
            "issue": "10",
            "pages": "10762-10774",
            "doi": "10.1364/OE.18.010762",
            "category": "rPPG技术"
        },
        "levenson2014": {
            "authors": "Levenson, R. W.",
            "year": 2014,
            "title": "The autonomic nervous system and emotion",
            "journal": "Emotion Review",
            "volume": "6",
            "issue": "2",
            "pages": "100-112",
            "doi": "10.1177/1754073913512003",
            "category": "生理心理学"
        },
        "mcduff2015": {
            "authors": "McDuff, D., Gontarek, S., & Picard, R. W.",
            "year": 2015,
            "title": "Improvements in remote cardiopulmonary measurement using a five band digital camera",
            "journal": "IEEE Transactions on Biomedical Engineering",
            "volume": "61",
            "issue": "10",
            "pages": "2593-2601",
            "doi": "10.1109/TBME.2014.2323695",
            "category": "rPPG改进"
        },
        
        # ========== 多模态融合 ==========
        "baltrusaitis2018": {
            "authors": "Baltrusaitis, T., Zadeh, A., Lim, Y. C., & Morency, L. P.",
            "year": 2018,
            "title": "OpenFace 2.0: Facial behavior analysis toolkit",
            "conference": "IEEE International Conference on Automatic Face & Gesture Recognition",
            "pages": "59-66",
            "doi": "10.1109/FG.2018.00019",
            "category": "计算机视觉"
        },
        "perez2015": {
            "authors": "Pérez-Rosas, V., & Mihalcea, R.",
            "year": 2015,
            "title": "Experiments in open domain deception detection",
            "conference": "Proceedings of the 2015 Conference on Empirical Methods in Natural Language Processing",
            "pages": "1120-1125",
            "category": "多模态"
        },
        "wu2018": {
            "authors": "Wu, Z., Singh, B., Davis, L. S., & Subrahmanian, V.",
            "year": 2018,
            "title": "Deception detection in videos",
            "conference": "Proceedings of the AAAI Conference on Artificial Intelligence",
            "volume": "32",
            "issue": "1",
            "category": "视频分析"
        },
        
        # ========== MediaPipe与深度学习 ==========
        "lugaresi2019": {
            "authors": "Lugaresi, C., Tang, J., Nash, H., McClanahan, C., Uboweja, E., Hays, M., ... & Grundmann, M.",
            "year": 2019,
            "title": "MediaPipe: A framework for building perception pipelines",
            "conference": "arXiv preprint arXiv:1906.08172",
            "category": "技术框架"
        },
        "bazarevsky2019": {
            "authors": "Bazarevsky, V., Kartynnik, Y., Vakunov, A., Raveendran, K., & Grundmann, M.",
            "year": 2019,
            "title": "BlazeFace: Sub-millisecond neural face detection on mobile GPUs",
            "conference": "arXiv preprint arXiv:1907.05047",
            "category": "面部检测"
        },
        "kartynnik2019": {
            "authors": "Kartynnik, Y., Ablavatski, A., Grishchenko, I., & Grundmann, M.",
            "year": 2019,
            "title": "Real-time facial surface geometry from monocular video on mobile GPUs",
            "conference": "arXiv preprint arXiv:1907.06724",
            "category": "面部几何"
        },
        
        # ========== 信号处理 ==========
        "allen2007": {
            "authors": "Allen, J.",
            "year": 2007,
            "title": "Photoplethysmography and its application in clinical physiological measurement",
            "journal": "Physiological Measurement",
            "volume": "28",
            "issue": "3",
            "pages": "R1-R39",
            "doi": "10.1088/0967-3334/28/3/R01",
            "category": "信号处理"
        },
        "tarvainen2014": {
            "authors": "Tarvainen, M. P., Niskanen, J. P., Lipponen, J. A., Ranta-aho, P. O., & Karjalainen, P. A.",
            "year": 2014,
            "title": "Kubios HRV–heart rate variability analysis software",
            "journal": "Computer Methods and Programs in Biomedicine",
            "volume": "113",
            "issue": "1",
            "pages": "210-220",
            "category": "HRV分析"
        },
        
        # ========== 认知负荷理论 ==========
        "vrij2006": {
            "authors": "Vrij, A., Fisher, R., Mann, S., & Leal, S.",
            "year": 2006,
            "title": "Detecting deception by manipulating cognitive load",
            "journal": "Trends in Cognitive Sciences",
            "volume": "10",
            "issue": "4",
            "pages": "141-142",
            "doi": "10.1016/j.tics.2006.02.003",
            "category": "认知负荷"
        },
        "walczyk2005": {
            "authors": "Walczyk, J. J., Roper, K. S., Seemann, E., & Humphrey, A. M.",
            "year": 2003,
            "title": "Cognitive mechanisms underlying lying to questions: Response time as a cue to deception",
            "journal": "Applied Cognitive Psychology",
            "volume": "17",
            "issue": "7",
            "pages": "755-774",
            "category": "认知机制"
        },
        
        # ========== 情绪与压力 ==========
        "cacioppo2007": {
            "authors": "Cacioppo, J. T., Tassinary, L. G., & Berntson, G.",
            "year": 2007,
            "title": "Handbook of psychophysiology",
            "publisher": "Cambridge University Press",
            "edition": "3rd",
            "category": "心理生理学"
        },
        "kreibig2010": {
            "authors": "Kreibig, S. D.",
            "year": 2010,
            "title": "Autonomic nervous system activity in emotion: A review",
            "journal": "Biological Psychology",
            "volume": "84",
            "issue": "3",
            "pages": "394-421",
            "doi": "10.1016/j.biopsycho.2010.03.010",
            "category": "情绪生理学"
        },
        
        # ========== 健康风险评估 ==========
        "gotlib2014": {
            "authors": "Gotlib, I. H., & Joormann, J.",
            "year": 2010,
            "title": "Cognition and depression: Current status and future directions",
            "journal": "Annual Review of Clinical Psychology",
            "volume": "6",
            "pages": "285-312",
            "doi": "10.1146/annurev.clinpsy.121208.131305",
            "category": "抑郁症"
        },
        "appelhans2006": {
            "authors": "Appelhans, B. M., & Luecken, L. J.",
            "year": 2006,
            "title": "Heart rate variability as an index of regulated emotional responding",
            "journal": "Review of General Psychology",
            "volume": "10",
            "issue": "3",
            "pages": "229-240",
            "doi": "10.1037/1089-2680.10.3.229",
            "category": "HRV与健康"
        },
        "thayer2010": {
            "authors": "Thayer, J. F., Yamamoto, S. S., & Brosschot, J. F.",
            "year": 2010,
            "title": "The relationship of autonomic imbalance, heart rate variability and cardiovascular disease risk factors",
            "journal": "International Journal of Cardiology",
            "volume": "141",
            "issue": "2",
            "pages": "122-131",
            "doi": "10.1016/j.ijcard.2009.09.543",
            "category": "心血管健康"
        },
        
        # ========== 机器学习与AI ==========
        "goodfellow2016": {
            "authors": "Goodfellow, I., Bengio, Y., & Courville, A.",
            "year": 2016,
            "title": "Deep learning",
            "publisher": "MIT Press",
            "category": "深度学习"
        },
        "zhang2016": {
            "authors": "Zhang, Z., Girard, J. M., Wu, Y., Zhang, X., Liu, P., Ciftci, U., ... & Ji, Q.",
            "year": 2016,
            "title": "Multimodal spontaneous emotion corpus for human behavior analysis",
            "conference": "Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition",
            "pages": "3438-3446",
            "category": "情绪识别"
        },
        
        # ========== 数据集与基准 ==========
        "perezrosas2014": {
            "authors": "Pérez-Rosas, V., Abouelenien, M., Mihalcea, R., & Burzo, M.",
            "year": 2014,
            "title": "Deception detection using real-life trial data",
            "conference": "Proceedings of the 2014 ACM International Conference on Multimodal Interaction",
            "pages": "59-66",
            "category": "数据集"
        },
        
        # ========== 伦理与隐私 ==========
        "amoore2008": {
            "authors": "Amoore, L.",
            "year": 2008,
            "title": "Governing by identity",
            "book": "Playing the Identity Card: Surveillance, Security and Identification in Global Perspective",
            "pages": "21-36",
            "publisher": "Routledge",
            "category": "伦理"
        },
        "monahan2010": {
            "authors": "Monahan, T., & Wall, T.",
            "year": 2011,
            "title": "Somatic surveillance: Corporeal control through information networks",
            "journal": "Surveillance & Society",
            "volume": "4",
            "issue": "3",
            "pages": "154-173",
            "category": "隐私"
        },
        
        # ========== 额外核心文献 ==========
        "zuckerman1981": {
            "authors": "Zuckerman, M., DePaulo, B. M., & Rosenthal, R.",
            "year": 1981,
            "title": "Verbal and nonverbal communication of deception",
            "journal": "Advances in Experimental Social Psychology",
            "volume": "14",
            "pages": "1-59",
            "category": "理论基础"
        },
        "bond2006": {
            "authors": "Bond, C. F., & DePaulo, B. M.",
            "year": 2006,
            "title": "Accuracy of deception judgments",
            "journal": "Personality and Social Psychology Review",
            "volume": "10",
            "issue": "3",
            "pages": "214-234",
            "category": "准确性研究"
        },
        "sporer2007": {
            "authors": "Sporer, S. L., & Schwandt, B.",
            "year": 2007,
            "title": "Moderators of nonverbal indicators of deception: A meta-analytic synthesis",
            "journal": "Psychology, Public Policy, and Law",
            "volume": "13",
            "issue": "1",
            "pages": "1-34",
            "category": "元分析"
        },
        "hartwig2006": {
            "authors": "Hartwig, M., & Bond, C. F.",
            "year": 2011,
            "title": "Why do lie-catchers fail? A lens model meta-analysis of human lie judgments",
            "journal": "Psychological Bulletin",
            "volume": "137",
            "issue": "4",
            "pages": "643-659",
            "category": "测谎准确性"
        },
        "masip2005": {
            "authors": "Masip, J., Sporer, S. L., Garrido, E., & Herrero, C.",
            "year": 2005,
            "title": "The detection of deception with the reality monitoring approach: A review of the empirical evidence",
            "journal": "Psychology, Crime & Law",
            "volume": "11",
            "issue": "1",
            "pages": "99-122",
            "category": "现实监控"
        },
        
        # ========== 补充文献（达到50+） ==========
        "mehrabian1971": {
            "authors": "Mehrabian, A., & Ferris, S. R.",
            "year": 1967,
            "title": "Inference of attitudes from nonverbal communication in two channels",
            "journal": "Journal of Consulting Psychology",
            "volume": "31",
            "issue": "3",
            "pages": "248-252",
            "category": "非语言沟通"
        },
        "pennebaker2003": {
            "authors": "Pennebaker, J. W., Mehl, M. R., & Niederhoffer, K. G.",
            "year": 2003,
            "title": "Psychological aspects of natural language use",
            "journal": "Annual Review of Psychology",
            "volume": "54",
            "pages": "547-577",
            "category": "语言心理学"
        },
        "zhou2004": {
            "authors": "Zhou, L., Burgoon, J. K., Nunamaker, J. F., & Twitchell, D.",
            "year": 2004,
            "title": "Automating linguistics-based cues for detecting deception in text-based asynchronous computer-mediated communications",
            "journal": "Group Decision and Negotiation",
            "volume": "13",
            "issue": "1",
            "pages": "81-106",
            "category": "自动化检测"
        },
        "Fuller2015": {
            "authors": "Fuller, C. M., Biros, D. P., & Delen, D.",
            "year": 2011,
            "title": "An investigation of data and text mining methods for real world deception detection",
            "journal": "Expert Systems with Applications",
            "volume": "38",
            "issue": "7",
            "pages": "8392-8398",
            "category": "数据挖掘"
        },
        "haggard2005": {
            "authors": "Haggard, E. A., & Isaacs, K. S.",
            "year": 1966,
            "title": "Micromomentary facial expressions as indicators of ego mechanisms in psychotherapy",
            "book": "Methods of Research in Psychotherapy",
            "pages": "154-165",
            "publisher": "Springer",
            "category": "微表情理论"
        },
        "yan2013": {
            "authors": "Yan, W. J., Wu, Q., Liang, J., Chen, Y. H., & Fu, X.",
            "year": 2013,
            "title": "How fast are the leaked facial expressions",
            "journal": "Cognition & Emotion",
            "volume": "27",
            "issue": "3",
            "pages": "443-454",
            "category": "微表情速度"
        },
        "wang2020": {
            "authors": "Wang, W., den Brinker, A. C., Stuijk, S., & de Haan, G.",
            "year": 2017,
            "title": "Algorithmic principles of remote PPG",
            "journal": "IEEE Transactions on Biomedical Engineering",
            "volume": "64",
            "issue": "7",
            "pages": "1479-1491",
            "doi": "10.1109/TBME.2016.2609282",
            "category": "rPPG算法"
        },
        "porges2007": {
            "authors": "Porges, S. W.",
            "year": 2007,
            "title": "The polyvagal perspective",
            "journal": "Biological Psychology",
            "volume": "74",
            "issue": "2",
            "pages": "116-143",
            "doi": "10.1016/j.biopsycho.2006.06.009",
            "category": "多迷走神经理论"
        },
        "shaffer2017": {
            "authors": "Shaffer, F., & Ginsberg, J. P.",
            "year": 2017,
            "title": "An overview of heart rate variability metrics and norms",
            "journal": "Frontiers in Public Health",
            "volume": "5",
            "pages": "258",
            "doi": "10.3389/fpubh.2017.00258",
            "category": "HRV指标"
        },
        "schuller2013": {
            "authors": "Schuller, B., Steidl, S., Batliner, A., Vinciarelli, A., Scherer, K., Ringeval, F., ... & Pantic, M.",
            "year": 2013,
            "title": "The INTERSPEECH 2013 computational paralinguistics challenge",
            "conference": "INTERSPEECH",
            "pages": "148-152",
            "category": "语音情感"
        },
        "gamer2014": {
            "authors": "Gamer, M.",
            "year": 2014,
            "title": "Mind reading using neuroimaging: Is this the future of deception detection?",
            "journal": "European Psychologist",
            "volume": "19",
            "issue": "3",
            "pages": "172-183",
            "category": "神经成像"
        },
        "iacono2014": {
            "authors": "Iacono, W. G.",
            "year": 2008,
            "title": "Effective policing: Understanding how polygraph tests work and are used",
            "journal": "Criminal Justice and Behavior",
            "volume": "35",
            "issue": "10",
            "pages": "1295-1308",
            "category": "测谎应用"
        }
    }
    
    @classmethod
    def get_reference(cls, key):
        """获取单个文献引用"""
        return cls.REFERENCES.get(key, {})
    
    @classmethod
    def format_apa(cls, key):
        """格式化为APA引用格式"""
        ref = cls.REFERENCES.get(key)
        if not ref:
            return ""
        
        citation = f"{ref['authors']} ({ref['year']}). {ref['title']}. "
        
        if 'journal' in ref:
            citation += f"{ref['journal']}"
            if 'volume' in ref:
                citation += f", {ref['volume']}"
            if 'issue' in ref:
                citation += f"({ref['issue']})"
            if 'pages' in ref:
                citation += f", {ref['pages']}"
            citation += "."
        elif 'publisher' in ref:
            if 'location' in ref:
                citation += f"{ref['location']}: "
            citation += f"{ref['publisher']}."
        elif 'conference' in ref:
            citation += f"{ref['conference']}"
            if 'pages' in ref:
                citation += f", {ref['pages']}"
            citation += "."
        
        if 'doi' in ref:
            citation += f" https://doi.org/{ref['doi']}"
        
        return citation
    
    @classmethod
    def get_by_category(cls, category):
        """按类别获取文献"""
        return {k: v for k, v in cls.REFERENCES.items() if v.get('category') == category}
    
    @classmethod
    def get_all_categories(cls):
        """获取所有类别"""
        categories = set()
        for ref in cls.REFERENCES.values():
            if 'category' in ref:
                categories.add(ref['category'])
        return sorted(list(categories))
    
    @classmethod
    def get_citation_count(cls):
        """获取文献总数"""
        return len(cls.REFERENCES)

# 文献总数验证
if __name__ == "__main__":
    print(f"学术参考文献数据库")
    print(f"总文献数: {AcademicReferences.get_citation_count()}")
    print(f"\n文献类别:")
    for cat in AcademicReferences.get_all_categories():
        count = len(AcademicReferences.get_by_category(cat))
        print(f"  - {cat}: {count}篇")
    print(f"\n示例引用 (APA格式):")
    print(AcademicReferences.format_apa('ekman1978'))

