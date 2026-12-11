# -*- coding: utf-8 -*-
import os, json, random
from kivy.app import App
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.behaviors import ButtonBehavior
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Ellipse, Rectangle
from kivy.core.text import LabelBase
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
import arabic_reshaper
from bidi.algorithm import get_display

# ---------- تنظیمات اولیه و مسیرها ----------
# مسیر پوشه assets به صورت داینامیک برای کامپیوتر و گوشی
APP_DIR = os.getcwd()
ASSET_DIR = os.path.join(APP_DIR, "assets")

# ثبت فونت از داخل پوشه assets
_fp = os.path.join(ASSET_DIR, "Vazirmatn-Regular.ttf")
if os.path.exists(_fp):
    LabelBase.register(name="Persian", fn_regular=_fp)
    FONT = "Persian"
else:
    # اگر فونت پیدا نشد، از فونت پیش‌فرض استفاده می‌کند تا برنامه کرش نکند
    FONT = "Roboto"
    print("WARNING: Vazirmatn font not found in assets folder!")

def fa(text):
    if not text: return ""
    clean_text = "".join(c for c in text if ord(c) < 0x1F000)
    return get_display(arabic_reshaper.reshape(clean_text))

# ---------- رنگ‌ها ----------
BG_MAIN = get_color_from_hex("#fefcf8")
COLORS = {
    1: get_color_from_hex("#a6c8e0"), # آبی-طوسی (غربال)
    2: get_color_from_hex("#ffeda3"), # زرد (بله/خیر بدون زمان)
    3: get_color_from_hex("#a8e6cf"), # سبز (بله/خیر زمانی)
    4: get_color_from_hex("#ffb6c1"), # صورتی (اعداد 1-100)
    5: get_color_from_hex("#f5b895")  # نارنجی (اعداد 1-200)
}
GAME_BG = {
    1: get_color_from_hex("#f0f7fa"), 2: get_color_from_hex("#fffbf0"),
    3: get_color_from_hex("#f0f8f1"), 4: get_color_from_hex("#fff0f5"),
    5: get_color_from_hex("#fdf3eb")
}
PURPLE = get_color_from_hex("#d8b4e2")
NILI = get_color_from_hex("#d0d1f5")
YELLOW = get_color_from_hex("#fdf6d8")
GREEN_BTN = get_color_from_hex("#81c784")
RED_BTN = get_color_from_hex("#e57373")
GRAY_BTN = get_color_from_hex("#bdbdbd")
TEXT = (0.2, 0.2, 0.2, 1)
WHITE = (1, 1, 1, 1)

def is_prime(n):
    if n < 2: return False
    if n < 4: return True
    if n % 2 == 0: return False
    for i in range(3, int(n**0.5)+1, 2):
        if n % i == 0: return False
    return True

# ---------- مدیریت فایل امتیازات (اصلاح شده برای اندروید) ----------
def get_score_file():
    try:
        app = App.get_running_app()
        if app:
            # در اندروید این مسیر قابل نوشتن است
            return os.path.join(app.user_data_dir, "scores.json")
    except:
        pass
    # برای کامپیوتر
    return os.path.join(APP_DIR, "scores.json")

def load_scores():
    path = get_score_file()
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f: 
                return json.load(f)
        except: 
            pass
    return {}

def save_scores(s):
    path = get_score_file()
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Could not save scores: {e}")

# ---------- کادرهای گرافیکی ----------
class RoundedCard(ButtonBehavior, BoxLayout):
    def __init__(self, color, radius=dp(20), shadow=True, **kw):
        super().__init__(**kw)
        with self.canvas.before:
            if shadow:
                self._shadow_color = Color(0, 0, 0, 0.1)
                self._shadow = RoundedRectangle(pos=(0,0), size=(0,0), radius=[radius])
            self._bg_color_inst = Color(*color)
            self._bg = RoundedRectangle(pos=(0,0), size=(0,0), radius=[radius])
        self._radius = radius
        self.bind(pos=self._update_rect, size=self._update_rect)
        
    def _update_rect(self, *_):
        if hasattr(self, '_shadow'):
            self._shadow.pos = (self.x - dp(2), self.y - dp(2))
            self._shadow.size = self.size
        self._bg.pos = self.pos
        self._bg.size = self.size
        
    def set_color(self, new_color):
        self._bg_color_inst.rgba = new_color

class BgScreen(Screen):
    def __init__(self, bg_color=BG_MAIN, **kw):
        super().__init__(**kw)
        with self.canvas.before:
            self._bg_color_inst = Color(*bg_color)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[0])
        self.bind(pos=self._upd, size=self._upd)
    def _upd(self, *_):
        self._bg.pos = self.pos; self._bg.size = self.size

class ConfettiWidget(FloatLayout):
    def __init__(self, is_record=False, **kw):
        super().__init__(**kw)
        self.particles = []
        colors = [get_color_from_hex(c) for c in ["#ff6b6b", "#feca57", "#48dbfb", "#ff9ff3", "#1dd1a1", "#54a0ff"]]
        for _ in range(150 if is_record else 80):
            c = random.choice(colors)
            size = random.randint(5, 12) if not is_record else random.randint(4, 8)
            x, y = random.randint(0, int(Window.width)), random.randint(int(Window.height), int(Window.height*2))
            with self.canvas:
                Color(*c)
                shape = Ellipse(pos=(x, y), size=(size, size)) if is_record and random.random() > 0.5 else Rectangle(pos=(x, y), size=(size, size*1.5))
            self.particles.append((shape, random.randint(3, 8), random.randint(-2, 2)))
        Clock.schedule_interval(self.update, 1/60)
    def update(self, dt):
        for shape, speed, drift in self.particles:
            shape.pos = (shape.pos[0] + drift, shape.pos[1] - speed)
            if shape.pos[1] < -20:
                shape.pos = (random.randint(0, int(Window.width)), Window.height + 20)
        return True

# ---------- موسیقی و صدا ----------
class AudioManager:
    def __init__(self):
        self.bgm = {}
        self.sfx = {}
        self.current_bgm = None
        self._fade_event = None
    def load(self):
        # اصلاح مسیر فایل‌های صوتی به پوشه assets
        for name in ("harmonic", "exciting"):
            path = os.path.join(ASSET_DIR, f"music_{name}.wav")
            if os.path.exists(path):
                s = SoundLoader.load(path)
                if s: 
                    s.loop = True; s.volume = 0; self.bgm[name] = s
        for name in ("click", "correct", "wrong", "win", "lose"):
            path = os.path.join(ASSET_DIR, f"sfx_{name}.wav")
            if os.path.exists(path):
                s = SoundLoader.load(path)
                if s: 
                    s.volume = 1.0; self.sfx[name] = s
        self.play_bgm("harmonic", 0.1)
        
    def play_bgm(self, name, fade=1.5):
        if name not in self.bgm or self.current_bgm == name: return
        if self._fade_event: self._fade_event.cancel()
        old, new = self.current_bgm, self.bgm[name]
        self.current_bgm = name
        new.volume = 0
        if new.state != 'play': new.play()
        steps = 20; interval = fade / steps; state = {'i':0}
        def step(dt):
            state['i'] += 1; t = state['i'] / steps
            new.volume = 0.4 * t
            if old and old in self.bgm:
                self.bgm[old].volume = 0.4 * (1-t)
                if t >= 1: self.bgm[old].stop()
            if t >= 1 and self._fade_event: self._fade_event.cancel()
        self._fade_event = Clock.schedule_interval(step, interval)
        
    def play_sfx(self, name):
        if name in self.sfx: self.sfx[name].play()

# ---------- پاپ‌آپ اطلاعات ----------
def show_creator_popup():
    content = FloatLayout()
    box = RoundedCard(color=YELLOW, radius=dp(20), orientation='vertical', padding=dp(20), spacing=dp(15), size_hint=(0.9, 0.85), pos_hint={'center_x':0.5, 'center_y':0.5})
    box.add_widget(Label(text=fa("[b]اطلاعات سازنده[/b]"), markup=True, font_name=FONT, font_size=dp(24), color=(0,0,0,1), size_hint_y=0.15))
    
    infos_box = BoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=0.7)
    infos = ["سازنده: زهرا فرج‌پور", "پایه: هشتم", "مدرسه: شهید بیاتی", "معلم راهنما: خانم فاطمه حسنلویی", "نام مدیر: سرکار خانم لطفی"]
    for info in infos:
        infos_box.add_widget(Label(text=fa(info), font_name=FONT, font_size=dp(16), color=(0,0,0,1)))
    box.add_widget(infos_box)
    
    close_btn = Button(text=fa("خروج"), font_name=FONT, font_size=dp(16), size_hint=(None,None), size=(dp(80), dp(40)), pos_hint={'right':0.95, 'top':0.95}, background_color=RED_BTN, color=WHITE, background_normal='')
    close_btn.bind(on_release=lambda x: popup.dismiss())
    box.add_widget(close_btn)
    
    content.add_widget(box)
    popup = Popup(title="", content=content, size_hint=(0.8, 0.6), background_color=(0,0,0,0), separator_color=(0,0,0,0), auto_dismiss=True)
    popup.open()

# ---------- منوی اصلی ----------
class MainMenu(BgScreen):
    def on_enter(self):
        self.clear_widgets()
        App.get_running_app().audio.play_bgm("harmonic")
        root = FloatLayout()
        
        title_box = RoundedCard(color=PURPLE, size_hint=(0.6, None), height=dp(60), pos_hint={'center_x':0.5, 'top':0.95})
        title_box.add_widget(Label(text=fa("شکار عدد اول"), font_name=FONT, font_size=dp(24), color=(0.2,0.1,0.3,1)))
        root.add_widget(title_box)

        # قرار دادن گرید درون ScrollView برای جلوگیری از بیرون زدن در گوشی‌های کوچک
        scroll = ScrollView(size_hint=(0.95, 0.65), pos_hint={'center_x':0.5, 'center_y':0.5})
        grid = GridLayout(cols=3, spacing=dp(15), padding=dp(10), size_hint_y=None)
        grid.bind(minimum_height=grid.setter('height'))
        
        app = App.get_running_app()
        secs = [(1, "بازی اول", "غربال اراتوستن\n۱ تا ۱۵۰"), 
                (2, "بازی دوم", "درست/نادرست\nبدون زمان"),
                (3, "بازی سوم", "درست/نادرست\nزمانی"),
                (4, "بازی چهارم", "انتخاب اعداد اول\n۱ تا ۱۰۰"),
                (5, "بازی پنجم", "انتخاب اعداد اول\n۱ تا ۲۰۰")]
        
        for sid, name, desc in secs:
            card = self._card(sid, name, desc, app)
            # تنظیم ارتفاع کارت‌ها برای اسکرول
            card.size_hint_y = None
            card.height = dp(200) 
            grid.add_widget(card)
            
        scroll.add_widget(grid)
        root.add_widget(scroll)

        info_box = RoundedCard(color=PURPLE, size_hint=(0.3, None), height=dp(40), pos_hint={'center_x':0.5, 'y':0.02})
        info_btn = Button(text=fa("اطلاعات سازنده"), font_name=FONT, font_size=dp(13), color=(0.2,0.1,0.3,1), background_color=(0,0,0,0), background_normal='')
        info_btn.bind(on_release=lambda x: show_creator_popup())
        info_box.add_widget(info_btn)
        root.add_widget(info_box)
        self.add_widget(root)

    def _card(self, sid, name, desc, app):
        data = app.get_section_data(sid)
        card = RoundedCard(color=COLORS[sid], orientation='vertical', padding=dp(10), spacing=dp(5))
        card.add_widget(Label(text=fa(name), font_name=FONT, font_size=dp(18), color=TEXT, size_hint_y=0.2))
        card.add_widget(Label(text=fa(desc), font_name=FONT, font_size=dp(12), color=(0.3,0.3,0.3,1), halign='center', size_hint_y=0.3))
        card.add_widget(Label(text=fa(f"قبلی: {data['last_score']}"), font_name=FONT, font_size=dp(11), color=(0.3,0.3,0.3,1), size_hint_y=0.15))
        card.add_widget(Label(text=fa(f"بهترین: {data['best_score']}"), font_name=FONT, font_size=dp(11), color=(0.3,0.3,0.3,1), size_hint_y=0.15))
        
        btn = Button(text=fa("ورود"), font_name=FONT, font_size=dp(14), background_color=WHITE, color=TEXT, background_normal='', size_hint_y=0.25)
        btn.bind(on_release=lambda x: self.go_to_section(app, sid))
        card.add_widget(btn)
        return card
        
    def go_to_section(self, app, sid):
        app.audio.play_sfx("click")
        app.show_section(sid)

# ---------- صفحه انتخاب مرحله ----------
class SectionScreen(BgScreen):
    def __init__(self, sid, **kw):
        super().__init__(bg_color=WHITE, **kw)
        self.sid = sid
    def on_enter(self):
        self.clear_widgets()
        App.get_running_app().audio.play_bgm("harmonic")
        app = App.get_running_app()
        data = app.get_section_data(self.sid)
        unlocked = data["unlocked_stage"]

        root = FloatLayout()
        
        back = Button(text=fa("بازگشت"), font_name=FONT, font_size=dp(14), size_hint=(None,None), size=(dp(90), dp(40)), pos_hint={'x':0.02, 'top':0.95}, background_color=RED_BTN, color=WHITE, background_normal='')
        back.bind(on_release=lambda b: self.go_back(app))
        root.add_widget(back)

        names = ["اول", "دوم", "سوم", "چهارم", "پنجم"]
        title_box = RoundedCard(color=PURPLE, size_hint=(0.5, None), height=dp(60), pos_hint={'center_x':0.5, 'top':0.9})
        title_box.add_widget(Label(text=fa(f"بازی {names[self.sid-1]}"), font_name=FONT, font_size=dp(22), color=(0.2,0.1,0.3,1)))
        root.add_widget(title_box)

        stages_box = BoxLayout(orientation='vertical', spacing=dp(15), size_hint=(0.7, 0.5), pos_hint={'center_x':0.5, 'y':0.1})
        for st, label in app.get_stages(self.sid):
            locked = st > unlocked
            card = RoundedCard(color=NILI if not locked else GRAY_BTN, size_hint_y=None, height=dp(60))
            txt = f"[قفل] مرحله {st}  |  {label}" if locked else f"مرحله {st}  |  {label}"
            card.add_widget(Label(text=fa(txt), font_name=FONT, font_size=dp(16), color=TEXT if not locked else (0.5,0.5,0.5,1)))
            if not locked:
                card.bind(on_release=lambda x, s=st: self.start_game(app, s))
            stages_box.add_widget(card)
        root.add_widget(stages_box)
        self.add_widget(root)

    def go_back(self, app):
        app.audio.play_sfx("click")
        app.go_main()

    def start_game(self, app, st):
        app.audio.play_sfx("click")
        app.start_stage(self.sid, st)

# ---------- بازی ۴ و ۵ (انتخاب اعداد اول) ----------
class SelectGameScreen(BgScreen):
    def __init__(self, sid, stage, max_num, time_limit, **kw):
        super().__init__(bg_color=GAME_BG[sid], **kw)
        self.sid, self.stage, self.max_num, self.time_limit = sid, stage, max_num, time_limit
        self._timer = None
    def on_enter(self):
        self.clear_widgets()
        App.get_running_app().audio.play_bgm("exciting")
        self.score = 0; self.selected = set(); self.finished = False
        self.time_left = self.time_limit
        self.primes = {n for n in range(2, self.max_num+1) if is_prime(n)}

        root = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        h = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(20))
        b = Button(text=fa("خروج"), size_hint_x=None, width=dp(80), font_name=FONT, background_color=RED_BTN, color=WHITE, background_normal='')
        b.bind(on_release=lambda x: self._exit()); h.add_widget(b)
        
        score_box = RoundedCard(color=WHITE, size_hint_x=0.3)
        score_box.add_widget(Label(text=fa(f"یافته: 0 از {len(self.primes)}"), font_name=FONT, font_size=dp(16), color=TEXT))
        h.add_widget(score_box)
        self.score_lbl = score_box.children[0]
        
        time_box = RoundedCard(color=RED_BTN, size_hint_x=0.3)
        time_box.add_widget(Label(text=fa(f"زمان: {self.time_limit}"), font_name=FONT, font_size=dp(16), color=WHITE))
        h.add_widget(time_box)
        self.time_lbl = time_box.children[0]
        root.add_widget(h)

        grid = GridLayout(cols=10, spacing=dp(4)) # 10 ستون برای موبایل بهتر است
        sc = ScrollView(); sc.add_widget(grid); root.add_widget(sc)
        self.buttons = {}
        for i in range(1, self.max_num+1):
            bb = RoundedCard(color=NILI, radius=dp(8), shadow=False, size_hint=(None, None), size=(dp(40), dp(40)))
            bb.add_widget(Label(text=str(i), font_name="Roboto", font_size=dp(16), color=TEXT))
            bb.bind(on_release=lambda x, n=i: self._click(n))
            grid.add_widget(bb); self.buttons[i] = bb
        self.add_widget(root)
        self._timer = Clock.schedule_interval(self._tick, 1)
        
    def _tick(self, dt):
        if self.finished: return
        self.time_left -= 1
        self.time_lbl.text = fa(f"زمان: {self.time_left}")
        if self.time_left <= 0: self._end(False)
        
    def _click(self, n):
        if self.finished or n in self.selected: return
        App.get_running_app().audio.play_sfx("click")
        self.selected.add(n)
        self.buttons[n].set_color(PURPLE)
        self.score_lbl.text = fa(f"یافته: {len(self.selected & self.primes)} از {len(self.primes)}")
        
        if self.primes.issubset(self.selected): self._end(True)
        
    def _end(self, won):
        if self.finished: return
        self.finished = True
        if self._timer: self._timer.cancel()
        
        for n in self.selected:
            if n in self.primes: self.buttons[n].set_color(GREEN_BTN)
            else: self.buttons[n].set_color(RED_BTN)
        for p in self.primes:
            if p not in self.selected: self.buttons[p].set_color(RED_BTN)
            
        multiplier = self.stage
        correct = len(self.selected & self.primes)
        wrong = len(self.selected - self.primes)
        missed = len(self.primes - self.selected)
        
        self.score = (correct * 10 * multiplier) - (wrong * 5 * multiplier) - (missed * 5 * multiplier)
        if self.score < 0: self.score = 0
        
        app = App.get_running_app()
        if won:
            app.audio.play_sfx("win")
            is_rec = app.update_score(self.sid, self.score, unlock_stage=min(self.stage+1, 3))
            Clock.schedule_once(lambda dt: app.show_win(self.score, is_rec, lambda: app.show_section(self.sid)), 1.5)
        else:
            app.audio.play_sfx("lose")
            app.update_score(self.sid, self.score)
            Clock.schedule_once(lambda dt: app.show_popup("پایان", f"زمان تمام شد!\nامتیاز: {self.score}", lambda: app.show_section(self.sid)), 1.5)
            
    def _exit(self):
        if self._timer: self._timer.cancel()
        self.finished = True
        App.get_running_app().show_section(self.sid)

# ---------- بازی ۲ و ۳ (درست/نادرست) ----------
class YesNoGameScreen(BgScreen):
    def __init__(self, sid, stage, max_num, count, time_limit, **kw):
        super().__init__(bg_color=GAME_BG[sid], **kw)
        self.sid, self.stage, self.max_num, self.count_total, self.time_limit = sid, stage, max_num, count, time_limit
        self._timer = None
        self.is_animating = False
    def on_enter(self):
        self.clear_widgets()
        App.get_running_app().audio.play_bgm("exciting")
        self.score = 0; self.count_done = 0; self.finished = False
        self.time_left = self.time_limit or 0
        self.current = None
        
        self.number_pool = list(range(1, self.max_num+1))
        random.shuffle(self.number_pool)

        root = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        
        h = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(20))
        b = Button(text=fa("خروج"), size_hint_x=None, width=dp(80), font_name=FONT, background_color=RED_BTN, color=WHITE, background_normal='')
        b.bind(on_release=lambda x: self._exit()); h.add_widget(b)
        
        score_box = RoundedCard(color=WHITE, size_hint_x=0.3)
        score_box.add_widget(Label(text=fa("امتیاز: پنهان"), font_name=FONT, font_size=dp(14), color=TEXT))
        h.add_widget(score_box)
        
        if self.time_limit:
            time_box = RoundedCard(color=RED_BTN, size_hint_x=0.3)
            time_box.add_widget(Label(text=fa(f"زمان: {self.time_limit}"), font_name=FONT, font_size=dp(16), color=WHITE))
            h.add_widget(time_box)
            self.info_lbl = time_box.children[0]
        else:
            time_box = RoundedCard(color=NILI, size_hint_x=0.3)
            time_box.add_widget(Label(text=fa(f"سوال 1 از {self.count_total}"), font_name=FONT, font_size=dp(16), color=TEXT))
            h.add_widget(time_box)
            self.info_lbl = time_box.children[0]
        root.add_widget(h)

        self.num_box = RoundedCard(color=WHITE, size_hint_y=0.4)
        self.num_lbl = Label(text="?", font_name="Roboto", font_size=dp(100), color=TEXT)
        self.num_box.add_widget(self.num_lbl)
        root.add_widget(self.num_box)

        self.btn_layout = BoxLayout(size_hint_y=0.2, spacing=dp(20))
        self.by = Button(text=fa("درست"), font_name=FONT, font_size=dp(22), background_color=GREEN_BTN, color=WHITE, background_normal='')
        self.by.bind(on_release=lambda x: self._answer(True)); self.btn_layout.add_widget(self.by)
        self.bn = Button(text=fa("نادرست"), font_name=FONT, font_size=dp(22), background_color=RED_BTN, color=WHITE, background_normal='')
        self.bn.bind(on_release=lambda x: self._answer(False)); self.btn_layout.add_widget(self.bn)
        root.add_widget(self.btn_layout)
        
        self.add_widget(root)
        self._pick()
        if self.time_limit: self._timer = Clock.schedule_interval(self._tick, 1)

    def _tick(self, dt):
        if self.finished: return
        self.time_left -= 1
        self.info_lbl.text = fa(f"زمان: {self.time_left}")
        if self.time_left <= 0: self._end(False)

    def _pick(self):
        if not self.number_pool:
            self.number_pool = list(range(1, self.max_num+1)); random.shuffle(self.number_pool)
        self.current = self.number_pool.pop()
        self.num_lbl.text = str(self.current)
        self.num_box.set_color(WHITE)

    def _answer(self, said_prime):
        if self.finished or self.is_animating: return
        self.is_animating = True
        
        correct = is_prime(self.current) == said_prime
        multiplier = self.stage
        if correct:
            self.score += 10 * multiplier
            self.num_box.set_color(GREEN_BTN)
            App.get_running_app().audio.play_sfx("correct")
        else:
            self.score -= 10 * multiplier
            self.num_box.set_color(RED_BTN)
            App.get_running_app().audio.play_sfx("wrong")
            
        if self.count_total:
            self.count_done += 1
            if self.count_done >= self.count_total:
                self.finished = True
                if self._timer: self._timer.cancel()
                Clock.schedule_once(lambda dt: self._end(True), 0.8)
                return
            self.info_lbl.text = fa(f"سوال {self.count_done+1} از {self.count_total}")
            
        Clock.schedule_once(lambda dt: self._next_round(), 0.8)

    def _next_round(self):
        self.is_animating = False
        self._pick()

    def _end(self, won):
        if self.finished and not self.is_animating: return
        self.finished = True
        if self._timer: self._timer.cancel()
        app = App.get_running_app()
        if won:
            app.audio.play_sfx("win")
            is_rec = app.update_score(self.sid, max(0, self.score), unlock_stage=min(self.stage+1, 3))
            app.show_win(max(0, self.score), is_rec, lambda: app.show_section(self.sid))
        else:
            app.audio.play_sfx("lose")
            app.update_score(self.sid, max(0, self.score))
            app.show_popup("پایان", f"زمان تمام شد!\nامتیاز: {max(0, self.score)}", lambda: app.show_section(self.sid))

    def _exit(self):
        if self._timer: self._timer.cancel()
        self.finished = True
        App.get_running_app().show_section(self.sid)

# ---------- بازی ۱ (غربال) ----------
class SieveGameScreen(BgScreen):
    def __init__(self, sid, stage, max_num, time_limit, **kw):
        super().__init__(bg_color=GAME_BG[sid], **kw)
        self.sid, self.stage, self.max_num, self.time_limit = sid, stage, max_num, time_limit
        self._timer = None
    def on_enter(self):
        self.clear_widgets()
        App.get_running_app().audio.play_bgm("exciting")
        self.time_left = self.time_limit
        self.score = 0; self.crossed = set(); self.finished = False
        self.primes = [n for n in range(2, self.max_num+1) if is_prime(n)]
        self.prime_index = 0; self.phase = "cross_one"

        root = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        h = BoxLayout(size_hint_y=None, height=dp(45), spacing=dp(15))
        b = Button(text=fa("خروج"), size_hint_x=None, width=dp(80), font_name=FONT, background_color=RED_BTN, color=WHITE, background_normal='')
        b.bind(on_release=lambda x: self._exit()); h.add_widget(b)
        score_box = RoundedCard(color=WHITE, size_hint_x=0.25); score_box.add_widget(Label(text=fa("امتیاز: پنهان"), font_name=FONT, font_size=dp(15), color=TEXT)); h.add_widget(score_box)
        time_box = RoundedCard(color=RED_BTN, size_hint_x=0.25); time_box.add_widget(Label(text=fa(f"زمان: {self.time_limit}"), font_name=FONT, font_size=dp(15), color=WHITE)); h.add_widget(time_box)
        self.time_lbl = time_box.children[0]
        root.add_widget(h)

        self.info_box = RoundedCard(color=NILI, size_hint_y=None, height=dp(70))
        self.info_lbl = Label(text=fa("مرحله ۱: ابتدا عدد ۱ را کلیک کنید تا خط بخورد."), font_name=FONT, font_size=dp(15), color=TEXT, halign='center')
        self.info_box.add_widget(self.info_lbl)
        root.add_widget(self.info_box)

        self.prime_display = Label(text="", font_name=FONT, font_size=dp(14), color=TEXT, size_hint_y=None, height=dp(30))
        root.add_widget(self.prime_display)

        grid = GridLayout(cols=10, spacing=dp(3)) # 10 ستون برای موبایل
        sc = ScrollView(size_hint_y=0.65); sc.add_widget(grid); root.add_widget(sc)
        self.buttons = {}
        for i in range(1, self.max_num+1):
            bb = RoundedCard(color=NILI, radius=dp(6), shadow=False)
            bb.add_widget(Label(text=str(i), font_name="Roboto", font_size=dp(12), color=TEXT))
            bb.bind(on_release=lambda x, n=i: self._cross(n))
            grid.add_widget(bb); self.buttons[i] = bb

        nb = Button(text=fa("عدد بعدی"), font_name=FONT, font_size=dp(16), background_color=GREEN_BTN, color=WHITE, size_hint_y=None, height=dp(50), background_normal='')
        nb.bind(on_release=lambda x: self._next()); root.add_widget(nb)
        self.add_widget(root)
        self._timer = Clock.schedule_interval(self._tick, 1)

    def _tick(self, dt):
        if self.finished: return
        self.time_left -= 1
        self.time_lbl.text = fa(f"زمان: {self.time_left}")
        if self.time_left <= 0: self._lose()

    def _cross(self, n):
        if self.finished or n in self.crossed: return
        App.get_running_app().audio.play_sfx("click")
        if self.phase == "cross_one":
            if n == 1:
                self.crossed.add(1); self.buttons[1].set_color(GRAY_BTN); self.buttons[1].children[0].color = (0.4,0.4,0.4,1)
                self.phase = "playing"; self._show_current()
            else: self._warn("ابتدا عدد ۱ را حذف کنید!")
            return
        if n == 1 or self.prime_index >= len(self.primes): return
        cur = self.primes[self.prime_index]
        self.crossed.add(n)
        ok = (n % cur == 0 and n != cur and not is_prime(n))
        if ok: 
            self.score += 3
            self.buttons[n].set_color(GREEN_BTN) 
            self.buttons[n].children[0].color = (0,0,0,1)
            App.get_running_app().audio.play_sfx("correct")
        else: 
            self.score -= 5
            self.buttons[n].set_color(RED_BTN) 
            self.buttons[n].children[0].color = (0,0,0,1)
            App.get_running_app().audio.play_sfx("wrong")

    def _show_current(self):
        if self.prime_index >= len(self.primes): return
        cur = self.primes[self.prime_index]
        self.info_lbl.text = fa(f"عدد فعلی: {cur}\nحالا تمام مضارب {cur} را که خط نخورده‌اند پیدا و خط بزنید.")
        nxt = self.primes[self.prime_index:self.prime_index+5]
        self.prime_display.text = fa(f"اعداد اول بعدی: {', '.join(map(str, nxt))}")

    def _next(self):
        if self.finished: return
        if self.phase == "cross_one": self._warn("ابتدا عدد ۱ را حذف کنید!"); return
        if self.prime_index >= len(self.primes): self._win(); return
        cur = self.primes[self.prime_index]
        all_m = [m for m in range(cur*2, self.max_num+1, cur)]
        crossed_m = [m for m in all_m if m in self.crossed]
        if all_m and len(crossed_m) < len(all_m) / 2:
            self._warn(f"حداقل نصف مضارب {cur} را باید خط بزنید!"); return
        self.prime_index += 1
        if (self.prime_index >= len(self.primes) or self.primes[self.prime_index]**2 > self.max_num): self._win(); return
        self._show_current()

    def _win(self):
        if self.finished: return
        self.finished = True
        if self._timer: self._timer.cancel()
        expected = {n for n in range(1, self.max_num+1) if n == 1 or not is_prime(n)}
        final = max(0, len(self.crossed & expected)*3 - len(self.crossed - expected)*10 - len(expected - self.crossed))
        app = App.get_running_app()
        app.audio.play_sfx("win")
        is_rec = app.update_score(self.sid, final, unlock_stage=2)
        app.show_win(final, is_rec, lambda: app.show_section(self.sid))

    def _lose(self):
        if self.finished: return
        self.finished = True
        if self._timer: self._timer.cancel()
        App.get_running_app().audio.play_sfx("lose")
        app = App.get_running_app()
        app.update_score(self.sid, 0)
        app.show_popup("باخت", "شما باختید.\nزمان تمام شد!", lambda: app.show_section(self.sid))

    def _warn(self, msg): App.get_running_app().show_popup("توجه", msg, None)
    def _exit(self):
        if self._timer: self._timer.cancel()
        self.finished = True
        App.get_running_app().show_section(self.sid)

# ---------- صفحه برد ----------
class WinScreen(BgScreen):
    def __init__(self, score, is_record, callback, **kw):
        super().__init__(bg_color=WHITE, **kw)
        self.score = score; self.is_record = is_record; self.callback = callback
    def on_enter(self):
        self.clear_widgets()
        App.get_running_app().audio.play_bgm("harmonic")
        root = FloatLayout()
        
        if self.is_record:
            title_txt = "رکورد جدید!"
            title_color = get_color_from_hex("#ff6b6b")
        else:
            title_txt = "تبریک! پایان بازی"
            title_color = GREEN_BTN

        box = RoundedCard(color=WHITE, orientation='vertical', size_hint=(0.7, 0.5), pos_hint={'center_x':0.5, 'center_y':0.5})
        box.add_widget(Label(text=fa(title_txt), font_name=FONT, font_size=dp(30), color=title_color, size_hint_y=0.4))
        box.add_widget(Label(text=fa(f"امتیاز شما: {self.score}"), font_name=FONT, font_size=dp(24), color=(0,0,0,1), size_hint_y=0.4))
        
        b = Button(text=fa("بازگشت"), font_name=FONT, font_size=dp(16), background_color=PURPLE, color=WHITE, background_normal='', size_hint_y=0.2)
        b.bind(on_release=lambda x: (App.get_running_app().audio.play_sfx("click"), self.callback()))
        box.add_widget(b)
        
        root.add_widget(box)
        self.add_widget(root)
        
        confetti = ConfettiWidget(is_record=self.is_record)
        self.add_widget(confetti)

# ---------- اپ اصلی ----------
class PrimeHuntApp(App):
    def build(self):
        self.title = "شکار عدد اول"
        Window.clearcolor = BG_MAIN
        self.scores = load_scores()
        self.audio = AudioManager()
        self.audio.load()
        self.sm = ScreenManager(transition=FadeTransition(duration=0.3))
        self.sm.add_widget(MainMenu(name="main"))
        return self.sm

    def get_section_data(self, sid):
        s = str(sid)
        if s not in self.scores:
            self.scores[s] = {"last_score": 0, "best_score": 0, "unlocked_stage": 1}
        return self.scores[s]

    def update_score(self, sid, score, unlock_stage=None):
        d = self.get_section_data(sid)
        d["last_score"] = score
        is_record = False
        if score > d["best_score"]:
            d["best_score"] = score
            is_record = True
        if unlock_stage: d["unlocked_stage"] = max(d["unlocked_stage"], unlock_stage)
        save_scores(self.scores)
        return is_record

    def go_main(self):
        for s in list(self.sm.screens):
            if s.name != "main": self.sm.remove_widget(s)
        self.audio.play_bgm("harmonic")
        self.sm.current = "main"

    def show_section(self, sid):
        for s in list(self.sm.screens):
            if s.name.startswith(("section_", "game_", "win")): self.sm.remove_widget(s)
        name = f"section_{sid}"
        self.sm.add_widget(SectionScreen(sid, name=name))
        self.sm.current = name

    def show_win(self, score, is_record, callback):
        for s in list(self.sm.screens):
            if s.name == "win": self.sm.remove_widget(s)
        self.sm.add_widget(WinScreen(score, is_record, callback, name="win"))
        self.sm.current = "win"

    def show_popup(self, title, msg, callback):
        c = RoundedCard(color=WHITE, orientation='vertical', padding=dp(20), spacing=dp(15))
        c.add_widget(Label(text=fa(msg), font_name=FONT, font_size=dp(16), color=TEXT, halign='center'))
        bb = Button(text=fa("باشه"), size_hint_y=None, height=dp(45), font_name=FONT, background_color=PURPLE, color=WHITE, background_normal='')
        c.add_widget(bb)
        p = Popup(title=fa(title), title_font=FONT, title_color=TEXT, content=c, size_hint=(0.7, 0.4), background_color=BG_MAIN, separator_color=PURPLE)
        def close(*_):
            p.dismiss()
            if callback: callback()
        bb.bind(on_release=close)
        p.open()

    def get_stages(self, sid):
        return {
            1: [(1,"۳۵۰ ثانیه")], 
            2: [(1,"۵ عدد"), (2,"۱۰ عدد"), (3,"۱۵ عدد")], 
            3: [(1,"۹۰ ثانیه"), (2,"۶۰ ثانیه"), (3,"۳۰ ثانیه")], 
            4: [(1,"۱۲۰ ثانیه"), (2,"۹۰ ثانیه"), (3,"۴۵ ثانیه")], 
            5: [(1,"۳۰۰ ثانیه"), (2,"۲۴۰ ثانیه"), (3,"۱۲۰ ثانیه")]  
        }.get(sid, [])

    def start_stage(self, sid, stage):
        for s in list(self.sm.screens):
            if s.name.startswith((f"game_{sid}_", "win")): self.sm.remove_widget(s)
        name = f"game_{sid}_{stage}"
        
        if sid == 1: 
            scr = SieveGameScreen(sid, stage, 150, 350, name=name)
        elif sid == 2: 
            scr = YesNoGameScreen(sid, stage, 100, {1:5, 2:10, 3:15}[stage], None, name=name)
        elif sid == 3: 
            scr = YesNoGameScreen(sid, stage, 100, None, {1:90, 2:60, 3:30}[stage], name=name)
        elif sid == 4: 
            scr = SelectGameScreen(sid, stage, 100, {1:120, 2:90, 3:45}[stage], name=name)
        elif sid == 5: 
            scr = SelectGameScreen(sid, stage, 200, {1:300, 2:240, 3:120}[stage], name=name)
        else: return
        
        self.sm.add_widget(scr); self.sm.current = name

    def on_stop(self):
        for s in self.audio.bgm.values():
            try: s.stop()
            except: pass

if __name__ == "__main__":
    PrimeHuntApp().run()