import tkinter as tk
from tkinter import messagebox, ttk, font
import random
import json
from pathlib import Path
import threading
import time
import pygame
import os

class GuessProvinceGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🎯 猜省份游戏 - 根据地级市猜省份")
        self.root.geometry("700x850")
        self.root.resizable(False, False)
        
        self.score = 0
        self.total_questions = 0
        self.current_city = None
        self.current_province = None
        self.used_cities = []
        self.music_playing = False
        self.music_thread = None
        
        self.setup_ui()
        self.load_data()
        self.init_music()
        self.next_question()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_ui(self):
        self.colors = {
            'primary': '#667eea',
            'secondary': '#764ba2',
            'success': '#10b981',
            'error': '#ef4444',
            'warning': '#f59e0b',
            'text': '#1f2937',
            'text_light': '#6b7280',
            'bg_light': '#f9fafb',
            'white': '#ffffff',
            'card': '#ffffff',
            'shadow': '#e5e7eb'
        }
        
        self.root.configure(bg=self.colors['bg_light'])
        
        self.create_gradient_background()
        
        main_frame = tk.Frame(self.root, bg=self.colors['bg_light'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        self.create_header(main_frame)
        self.create_stats_panel(main_frame)
        self.create_question_card(main_frame)
        self.create_answer_section(main_frame)
        self.create_control_panel(main_frame)
        self.create_progress_section(main_frame)
    
    def create_gradient_background(self):
        canvas = tk.Canvas(self.root, width=700, height=200, highlightthickness=0)
        canvas.place(x=0, y=0, relwidth=1, relheight=0.25)
        
        for i in range(200):
            color = self.interpolate_color(self.colors['primary'], self.colors['secondary'], i/200)
            canvas.create_line(0, i, 700, i, fill=color, width=1)
        
        canvas.create_text(350, 70, text="🎯", font=("Segoe UI Emoji", 48), fill="white")
        canvas.create_text(350, 130, text="猜省份游戏", font=("Microsoft YaHei", 28, "bold"), fill="white")
        canvas.create_text(350, 165, text="根据地级市猜出所属省份", font=("Microsoft YaHei", 11), fill="#e0e7ff")
    
    def interpolate_color(self, color1, color2, factor):
        r1, g1, b1 = int(color1[1:3], 16), int(color1[3:5], 16), int(color1[5:7], 16)
        r2, g2, b2 = int(color2[1:3], 16), int(color2[3:5], 16), int(color2[5:7], 16)
        
        r = int(r1 + (r2 - r1) * factor)
        g = int(g1 + (g2 - g1) * factor)
        b = int(b1 + (b2 - b1) * factor)
        
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def create_header(self, parent):
        header_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.music_button = tk.Button(
            header_frame,
            text="🎵 开启音乐",
            font=("Microsoft YaHei", 10),
            bg=self.colors['white'],
            fg=self.colors['text'],
            activebackground=self.colors['primary'],
            activeforeground='white',
            relief=tk.FLAT,
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.toggle_music
        )
        self.music_button.pack(side=tk.RIGHT)
    
    def create_stats_panel(self, parent):
        stats_frame = tk.Frame(parent, bg=self.colors['card'], relief=tk.FLAT, bd=0)
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.create_card(stats_frame, "📊 得分", "0", self.colors['primary'], 0, 0, 1, 1)
        self.create_card(stats_frame, "✅ 正确", "0", self.colors['success'], 1, 0, 1, 1)
        self.create_card(stats_frame, "❌ 错误", "0", self.colors['error'], 2, 0, 1, 1)
        self.create_card(stats_frame, "📝 进度", "0/293", self.colors['warning'], 3, 0, 1, 1)
    
    def create_card(self, parent, title, value, color, row, col, rowspan, colspan):
        card_frame = tk.Frame(parent, bg=self.colors['card'], padx=10, pady=10)
        card_frame.grid(row=row, column=col, rowspan=rowspan, columnspan=colspan, sticky="nsew", padx=5)
        parent.grid_columnconfigure(col, weight=1)
        
        tk.Label(
            card_frame,
            text=title,
            font=("Microsoft YaHei", 9),
            bg=self.colors['card'],
            fg=self.colors['text_light']
        ).pack(pady=(0, 5))
        
        value_label = tk.Label(
            card_frame,
            text=value,
            font=("Microsoft YaHei", 18, "bold"),
            bg=self.colors['card'],
            fg=color
        )
        value_label.pack()
        
        if title == "📊 得分":
            self.score_label = value_label
        elif title == "✅ 正确":
            self.correct_label = value_label
        elif title == "❌ 错误":
            self.wrong_label = value_label
        elif title == "📝 进度":
            self.progress_label = value_label
    
    def create_question_card(self, parent):
        card_frame = tk.Frame(parent, bg=self.colors['card'], relief=tk.FLAT, bd=0)
        card_frame.pack(fill=tk.X, pady=(0, 20))
        
        inner_frame = tk.Frame(card_frame, bg=self.colors['card'], padx=30, pady=30)
        inner_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(
            inner_frame,
            text="📍 当前城市",
            font=("Microsoft YaHei", 11),
            bg=self.colors['card'],
            fg=self.colors['text_light']
        ).pack(pady=(0, 15))
        
        self.city_label = tk.Label(
            inner_frame,
            text="",
            font=("Microsoft YaHei", 32, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        )
        self.city_label.pack(pady=(0, 20))
        
        self.result_label = tk.Label(
            inner_frame,
            text="",
            font=("Microsoft YaHei", 14, "bold"),
            bg=self.colors['card'],
            fg=self.colors['text']
        )
        self.result_label.pack(pady=10)
    
    def create_answer_section(self, parent):
        answer_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        answer_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(
            answer_frame,
            text="请输入所属省份:",
            font=("Microsoft YaHei", 11),
            bg=self.colors['bg_light'],
            fg=self.colors['text_light']
        ).pack(pady=(0, 10))
        
        self.answer_entry = tk.Entry(
            answer_frame,
            font=("Microsoft YaHei", 14),
            bg=self.colors['white'],
            fg=self.colors['text'],
            relief=tk.FLAT,
            bd=0,
            padx=15,
            pady=12
        )
        self.answer_entry.pack(fill=tk.X, pady=(0, 15))
        self.answer_entry.bind('<Return>', lambda e: self.check_answer())
        self.answer_entry.bind('<FocusIn>', lambda e: self.on_entry_focus_in())
        self.answer_entry.bind('<FocusOut>', lambda e: self.on_entry_focus_out())
        
        self.create_entry_border(answer_frame)
    
    def create_entry_border(self, parent):
        self.entry_border = tk.Frame(parent, bg=self.colors['shadow'], height=2)
        self.entry_border.place(x=0, y=52, relwidth=1)
    
    def on_entry_focus_in(self):
        self.entry_border.config(bg=self.colors['primary'])
    
    def on_entry_focus_out(self):
        self.entry_border.config(bg=self.colors['shadow'])
    
    def create_control_panel(self, parent):
        button_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        button_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.submit_button = self.create_button(
            button_frame,
            "✓ 提交答案",
            self.colors['success'],
            self.check_answer
        )
        self.submit_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        self.next_button = self.create_button(
            button_frame,
            "→ 下一题",
            self.colors['primary'],
            self.next_question
        )
        self.next_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        self.hint_button = self.create_button(
            button_frame,
            "💡 提示",
            self.colors['warning'],
            self.show_hint
        )
        self.hint_button.pack(side=tk.LEFT, fill=tk.X, expand=True)
    
    def create_button(self, parent, text, color, command):
        button = tk.Button(
            parent,
            text=text,
            font=("Microsoft YaHei", 11, "bold"),
            bg=color,
            fg='white',
            activebackground=self.darken_color(color, 10),
            activeforeground='white',
            relief=tk.FLAT,
            padx=20,
            pady=15,
            cursor='hand2',
            command=command,
            bd=0
        )
        return button
    
    def darken_color(self, color, percent):
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        factor = (100 - percent) / 100
        r = int(r * factor)
        g = int(g * factor)
        b = int(b * factor)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def create_progress_section(self, parent):
        progress_frame = tk.Frame(parent, bg=self.colors['bg_light'])
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            progress_frame,
            text="学习进度",
            font=("Microsoft YaHei", 10),
            bg=self.colors['bg_light'],
            fg=self.colors['text_light']
        ).pack(pady=(0, 8))
        
        self.progress_canvas = tk.Canvas(
            progress_frame,
            height=8,
            bg=self.colors['shadow'],
            highlightthickness=0
        )
        self.progress_canvas.pack(fill=tk.X)
        
        self.progress_bar = self.progress_canvas.create_rectangle(
            0, 0, 0, 8,
            fill=self.colors['primary'],
            outline=""
        )
        
        self.progress_percentage = tk.Label(
            progress_frame,
            text="0%",
            font=("Microsoft YaHei", 9),
            bg=self.colors['bg_light'],
            fg=self.colors['text_light']
        )
        self.progress_percentage.pack(pady=(5, 0))
    
    def init_music(self):
        try:
            pygame.mixer.init()
            self.music_available = True
        except:
            self.music_available = False
            self.music_button.config(state='disabled', text="🎵 音乐不可用")
    
    def toggle_music(self):
        if not self.music_available:
            return
        
        if self.music_playing:
            self.stop_music()
        else:
            self.start_music()
    
    def start_music(self):
        if not self.music_available:
            return
        
        self.music_playing = True
        self.music_button.config(text="🎵 停止音乐")
        
        self.music_thread = threading.Thread(target=self.play_background_music, daemon=True)
        self.music_thread.start()
    
    def stop_music(self):
        self.music_playing = False
        self.music_button.config(text="🎵 开启音乐")
        
        try:
            pygame.mixer.music.stop()
        except:
            pass
    
    def play_background_music(self):
        try:
            music_file = Path(__file__).parent / "background_music.mp3"
            
            if music_file.exists():
                pygame.mixer.music.load(str(music_file))
                pygame.mixer.music.set_volume(0.3)
                pygame.mixer.music.play(-1)
                
                while self.music_playing:
                    time.sleep(0.1)
            else:
                self.generate_and_play_music()
        except Exception as e:
            print(f"Music error: {e}")
            self.music_playing = False
            self.music_button.config(text="🎵 音乐不可用")
    
    def generate_and_play_music(self):
        try:
            import numpy as np
            
            sample_rate = 44100
            duration = 60
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            
            frequencies = [261.63, 293.66, 329.63, 349.23, 392.00, 440.00, 493.88]
            music = np.zeros_like(t)
            
            for i, freq in enumerate(frequencies):
                segment = t[i * len(t) // len(frequencies): (i + 1) * len(t) // len(frequencies)]
                music[i * len(t) // len(frequencies): (i + 1) * len(t) // len(frequencies)] = 0.3 * np.sin(2 * np.pi * freq * segment)
            
            music = (music * 32767).astype(np.int16)
            music = np.column_stack((music, music))
            
            sound = pygame.sndarray.make_sound(music)
            
            while self.music_playing:
                sound.play()
                while pygame.mixer.get_busy() and self.music_playing:
                    time.sleep(0.1)
        except:
            pass
    
    def play_sound_effect(self, sound_type):
        try:
            if not self.music_available:
                return
            
            import numpy as np
            
            sample_rate = 44100
            duration = 0.3
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            
            if sound_type == 'correct':
                freq = 523.25
            else:
                freq = 196.00
            
            wave = 0.3 * np.sin(2 * np.pi * freq * t)
            wave = (wave * 32767).astype(np.int16)
            wave = np.column_stack((wave, wave))
            
            sound = pygame.sndarray.make_sound(wave)
            sound.play()
        except:
            pass
    
    def load_data(self):
        self.city_province_data = {
            "北京": ["北京市"],
            "天津": ["天津市"],
            "上海": ["上海市"],
            "重庆": ["重庆市"],
            "石家庄": ["河北省"],
            "唐山": ["河北省"],
            "秦皇岛": ["河北省"],
            "邯郸": ["河北省"],
            "邢台": ["河北省"],
            "保定": ["河北省"],
            "张家口": ["河北省"],
            "承德": ["河北省"],
            "沧州": ["河北省"],
            "廊坊": ["河北省"],
            "衡水": ["河北省"],
            "太原": ["山西省"],
            "大同": ["山西省"],
            "阳泉": ["山西省"],
            "长治": ["山西省"],
            "晋城": ["山西省"],
            "朔州": ["山西省"],
            "晋中": ["山西省"],
            "运城": ["山西省"],
            "忻州": ["山西省"],
            "临汾": ["山西省"],
            "吕梁": ["山西省"],
            "呼和浩特": ["内蒙古自治区"],
            "包头": ["内蒙古自治区"],
            "乌海": ["内蒙古自治区"],
            "赤峰": ["内蒙古自治区"],
            "通辽": ["内蒙古自治区"],
            "鄂尔多斯": ["内蒙古自治区"],
            "呼伦贝尔": ["内蒙古自治区"],
            "巴彦淖尔": ["内蒙古自治区"],
            "乌兰察布": ["内蒙古自治区"],
            "沈阳": ["辽宁省"],
            "大连": ["辽宁省"],
            "鞍山": ["辽宁省"],
            "抚顺": ["辽宁省"],
            "本溪": ["辽宁省"],
            "丹东": ["辽宁省"],
            "锦州": ["辽宁省"],
            "营口": ["辽宁省"],
            "阜新": ["辽宁省"],
            "辽阳": ["辽宁省"],
            "盘锦": ["辽宁省"],
            "铁岭": ["辽宁省"],
            "朝阳": ["辽宁省"],
            "葫芦岛": ["辽宁省"],
            "长春": ["吉林省"],
            "吉林": ["吉林省"],
            "四平": ["吉林省"],
            "辽源": ["吉林省"],
            "通化": ["吉林省"],
            "白山": ["吉林省"],
            "松原": ["吉林省"],
            "白城": ["吉林省"],
            "哈尔滨": ["黑龙江省"],
            "齐齐哈尔": ["黑龙江省"],
            "鸡西": ["黑龙江省"],
            "鹤岗": ["黑龙江省"],
            "双鸭山": ["黑龙江省"],
            "大庆": ["黑龙江省"],
            "伊春": ["黑龙江省"],
            "佳木斯": ["黑龙江省"],
            "七台河": ["黑龙江省"],
            "牡丹江": ["黑龙江省"],
            "黑河": ["黑龙江省"],
            "绥化": ["黑龙江省"],
            "南京": ["江苏省"],
            "无锡": ["江苏省"],
            "徐州": ["江苏省"],
            "常州": ["江苏省"],
            "苏州": ["江苏省"],
            "南通": ["江苏省"],
            "连云港": ["江苏省"],
            "淮安": ["江苏省"],
            "盐城": ["江苏省"],
            "扬州": ["江苏省"],
            "镇江": ["江苏省"],
            "泰州": ["江苏省"],
            "宿迁": ["江苏省"],
            "杭州": ["浙江省"],
            "宁波": ["浙江省"],
            "温州": ["浙江省"],
            "嘉兴": ["浙江省"],
            "湖州": ["浙江省"],
            "绍兴": ["浙江省"],
            "金华": ["浙江省"],
            "衢州": ["浙江省"],
            "舟山": ["浙江省"],
            "台州": ["浙江省"],
            "丽水": ["浙江省"],
            "合肥": ["安徽省"],
            "芜湖": ["安徽省"],
            "蚌埠": ["安徽省"],
            "淮南": ["安徽省"],
            "马鞍山": ["安徽省"],
            "淮北": ["安徽省"],
            "铜陵": ["安徽省"],
            "安庆": ["安徽省"],
            "黄山": ["安徽省"],
            "滁州": ["安徽省"],
            "阜阳": ["安徽省"],
            "宿州": ["安徽省"],
            "六安": ["安徽省"],
            "亳州": ["安徽省"],
            "池州": ["安徽省"],
            "宣城": ["安徽省"],
            "福州": ["福建省"],
            "厦门": ["福建省"],
            "莆田": ["福建省"],
            "三明": ["福建省"],
            "泉州": ["福建省"],
            "漳州": ["福建省"],
            "南平": ["福建省"],
            "龙岩": ["福建省"],
            "宁德": ["福建省"],
            "南昌": ["江西省"],
            "景德镇": ["江西省"],
            "萍乡": ["江西省"],
            "九江": ["江西省"],
            "新余": ["江西省"],
            "鹰潭": ["江西省"],
            "赣州": ["江西省"],
            "吉安": ["江西省"],
            "宜春": ["江西省"],
            "抚州": ["江西省"],
            "上饶": ["江西省"],
            "济南": ["山东省"],
            "青岛": ["山东省"],
            "淄博": ["山东省"],
            "枣庄": ["山东省"],
            "东营": ["山东省"],
            "烟台": ["山东省"],
            "潍坊": ["山东省"],
            "济宁": ["山东省"],
            "泰安": ["山东省"],
            "威海": ["山东省"],
            "日照": ["山东省"],
            "临沂": ["山东省"],
            "德州": ["山东省"],
            "聊城": ["山东省"],
            "滨州": ["山东省"],
            "菏泽": ["山东省"],
            "郑州": ["河南省"],
            "开封": ["河南省"],
            "洛阳": ["河南省"],
            "平顶山": ["河南省"],
            "安阳": ["河南省"],
            "鹤壁": ["河南省"],
            "新乡": ["河南省"],
            "焦作": ["河南省"],
            "濮阳": ["河南省"],
            "许昌": ["河南省"],
            "漯河": ["河南省"],
            "三门峡": ["河南省"],
            "南阳": ["河南省"],
            "商丘": ["河南省"],
            "信阳": ["河南省"],
            "周口": ["河南省"],
            "驻马店": ["河南省"],
            "武汉": ["湖北省"],
            "黄石": ["湖北省"],
            "十堰": ["湖北省"],
            "宜昌": ["湖北省"],
            "襄阳": ["湖北省"],
            "鄂州": ["湖北省"],
            "荆门": ["湖北省"],
            "孝感": ["湖北省"],
            "荆州": ["湖北省"],
            "黄冈": ["湖北省"],
            "咸宁": ["湖北省"],
            "随州": ["湖北省"],
            "长沙": ["湖南省"],
            "株洲": ["湖南省"],
            "湘潭": ["湖南省"],
            "衡阳": ["湖南省"],
            "邵阳": ["湖南省"],
            "岳阳": ["湖南省"],
            "常德": ["湖南省"],
            "张家界": ["湖南省"],
            "益阳": ["湖南省"],
            "郴州": ["湖南省"],
            "永州": ["湖南省"],
            "怀化": ["湖南省"],
            "娄底": ["湖南省"],
            "广州": ["广东省"],
            "韶关": ["广东省"],
            "深圳": ["广东省"],
            "珠海": ["广东省"],
            "汕头": ["广东省"],
            "佛山": ["广东省"],
            "江门": ["广东省"],
            "湛江": ["广东省"],
            "茂名": ["广东省"],
            "肇庆": ["广东省"],
            "惠州": ["广东省"],
            "梅州": ["广东省"],
            "汕尾": ["广东省"],
            "河源": ["广东省"],
            "阳江": ["广东省"],
            "清远": ["广东省"],
            "东莞": ["广东省"],
            "中山": ["广东省"],
            "潮州": ["广东省"],
            "揭阳": ["广东省"],
            "云浮": ["广东省"],
            "南宁": ["广西壮族自治区"],
            "柳州": ["广西壮族自治区"],
            "桂林": ["广西壮族自治区"],
            "梧州": ["广西壮族自治区"],
            "北海": ["广西壮族自治区"],
            "防城港": ["广西壮族自治区"],
            "钦州": ["广西壮族自治区"],
            "贵港": ["广西壮族自治区"],
            "玉林": ["广西壮族自治区"],
            "百色": ["广西壮族自治区"],
            "贺州": ["广西壮族自治区"],
            "河池": ["广西壮族自治区"],
            "来宾": ["广西壮族自治区"],
            "崇左": ["广西壮族自治区"],
            "海口": ["海南省"],
            "三亚": ["海南省"],
            "三沙": ["海南省"],
            "儋州": ["海南省"],
            "成都": ["四川省"],
            "自贡": ["四川省"],
            "攀枝花": ["四川省"],
            "泸州": ["四川省"],
            "德阳": ["四川省"],
            "绵阳": ["四川省"],
            "广元": ["四川省"],
            "遂宁": ["四川省"],
            "内江": ["四川省"],
            "乐山": ["四川省"],
            "南充": ["四川省"],
            "眉山": ["四川省"],
            "宜宾": ["四川省"],
            "广安": ["四川省"],
            "达州": ["四川省"],
            "雅安": ["四川省"],
            "巴中": ["四川省"],
            "资阳": ["四川省"],
            "贵阳": ["贵州省"],
            "六盘水": ["贵州省"],
            "遵义": ["贵州省"],
            "安顺": ["贵州省"],
            "毕节": ["贵州省"],
            "铜仁": ["贵州省"],
            "昆明": ["云南省"],
            "曲靖": ["云南省"],
            "玉溪": ["云南省"],
            "保山": ["云南省"],
            "昭通": ["云南省"],
            "丽江": ["云南省"],
            "普洱": ["云南省"],
            "临沧": ["云南省"],
            "拉萨": ["西藏自治区"],
            "日喀则": ["西藏自治区"],
            "昌都": ["西藏自治区"],
            "林芝": ["西藏自治区"],
            "山南": ["西藏自治区"],
            "那曲": ["西藏自治区"],
            "西安": ["陕西省"],
            "铜川": ["陕西省"],
            "宝鸡": ["陕西省"],
            "咸阳": ["陕西省"],
            "渭南": ["陕西省"],
            "延安": ["陕西省"],
            "汉中": ["陕西省"],
            "榆林": ["陕西省"],
            "安康": ["陕西省"],
            "商洛": ["陕西省"],
            "兰州": ["甘肃省"],
            "嘉峪关": ["甘肃省"],
            "金昌": ["甘肃省"],
            "白银": ["甘肃省"],
            "天水": ["甘肃省"],
            "武威": ["甘肃省"],
            "张掖": ["甘肃省"],
            "平凉": ["甘肃省"],
            "酒泉": ["甘肃省"],
            "庆阳": ["甘肃省"],
            "定西": ["甘肃省"],
            "陇南": ["甘肃省"],
            "西宁": ["青海省"],
            "海东": ["青海省"],
            "银川": ["宁夏回族自治区"],
            "石嘴山": ["宁夏回族自治区"],
            "吴忠": ["宁夏回族自治区"],
            "固原": ["宁夏回族自治区"],
            "中卫": ["宁夏回族自治区"],
            "乌鲁木齐": ["新疆维吾尔自治区"],
            "克拉玛依": ["新疆维吾尔自治区"],
            "吐鲁番": ["新疆维吾尔自治区"],
            "哈密": ["新疆维吾尔自治区"],
            "昌吉": ["新疆维吾尔自治区"],
            "博尔塔拉": ["新疆维吾尔自治区"],
            "巴音郭楞": ["新疆维吾尔自治区"],
            "阿克苏": ["新疆维吾尔自治区"],
            "克孜勒苏": ["新疆维吾尔自治区"],
            "喀什": ["新疆维吾尔自治区"],
            "和田": ["新疆维吾尔自治区"],
            "伊犁": ["新疆维吾尔自治区"],
            "塔城": ["新疆维吾尔自治区"],
            "阿勒泰": ["新疆维吾尔自治区"]
        }
        
        self.all_cities = list(self.city_province_data.keys())
        self.correct_count = 0
        self.wrong_count = 0
    
    def next_question(self):
        if len(self.used_cities) >= len(self.all_cities):
            messagebox.showinfo("游戏结束", f"恭喜你完成了所有题目！\n\n最终得分: {self.score}\n正确: {self.correct_count}\n错误: {self.wrong_count}")
            self.on_closing()
            return
        
        available_cities = [city for city in self.all_cities if city not in self.used_cities]
        self.current_city = random.choice(available_cities)
        self.current_province = self.city_province_data[self.current_city][0]
        self.used_cities.append(self.current_city)
        
        self.city_label.config(text=self.current_city)
        self.result_label.config(text="")
        self.answer_entry.delete(0, tk.END)
        self.answer_entry.config(state='normal')
        self.submit_button.config(state='normal')
        self.answer_entry.focus()
        
        progress = len(self.used_cities)
        total = len(self.all_cities)
        percentage = int((progress / total) * 100)
        
        self.progress_label.config(text=f"{progress}/{total}")
        self.progress_canvas.coords(self.progress_bar, 0, 0, (progress / total) * self.progress_canvas.winfo_width(), 8)
        self.progress_percentage.config(text=f"{percentage}%")
    
    def check_answer(self):
        user_answer = self.answer_entry.get().strip()
        
        if not user_answer:
            messagebox.showwarning("提示", "请输入答案！")
            return
        
        self.total_questions += 1
        
        if user_answer == self.current_province:
            self.score += 1
            self.correct_count += 1
            self.result_label.config(text="✅ 回答正确！", fg=self.colors['success'])
            self.score_label.config(text=str(self.score))
            self.correct_label.config(text=str(self.correct_count))
            self.play_sound_effect('correct')
        else:
            self.wrong_count += 1
            self.result_label.config(text=f"❌ 回答错误！正确答案是: {self.current_province}", fg=self.colors['error'])
            self.wrong_label.config(text=str(self.wrong_count))
            self.play_sound_effect('wrong')
        
        self.answer_entry.config(state='disabled')
        self.submit_button.config(state='disabled')
    
    def show_hint(self):
        if self.current_province:
            hint = self.current_province[0] + "****"
            messagebox.showinfo("💡 提示", f"省份首字: {hint}")
    
    def on_closing(self):
        self.music_playing = False
        try:
            pygame.mixer.music.stop()
        except:
            pass
        self.root.destroy()

def main():
    root = tk.Tk()
    app = GuessProvinceGame(root)
    root.mainloop()

if __name__ == "__main__":
    main()