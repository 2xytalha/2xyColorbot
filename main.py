import time
import sys
import ctypes
import winsound
import mss
import json
import os
import keyboard
import threading
import random
from datetime import datetime
# import pydirectinput # Removed for Interception
from colorama import Fore, Back, Style, init

import interception

# Initialize Colorama (strip=False keeps ANSI codes on Windows)
init(autoreset=True, strip=False)

def _enable_ansi():
    """Enable ANSI escape codes and set console title to Spotify."""
    try:
        kernel = ctypes.windll.kernel32
        # Set console window title → Task Manager shows "Spotify"
        kernel.SetConsoleTitleW("Spotify")
        # Enable ANSI virtual terminal processing (no cls flicker)
        handle = kernel.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_ulong()
        kernel.GetConsoleMode(handle, ctypes.byref(mode))
        kernel.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass

# --- Constants & Config ---
CONFIG_FILE = "config.json"
DEFAULT_CONFIG = {
    "target_rgb": [254, 80, 255],  # Default trigger color
    "tolerance": 50,
    "fov": 5,
    "trigger_key": "k",  
    "delay_min": 0.02,
    "delay_max": 0.05,
    "duration_min": 0.10,
    "duration_max": 0.15,
    "sound_enabled": False,
    "language": None,  # None = ask on first launch
    "performance_mode": "normal", # normal, high, ultra
    "process_priority": "high" # normal, high, realtime
}

# --- Localization ---
LOCALIZATION = {
    "TR": {
        "status_active": "AKTİF",
        "status_passive": "PASİF",
        "target": "HEDEF",
        "fov": "FOV",
        "start_stop": "BAŞLAT / DURDUR",
        "define_color": "RENK TANIMLA (Mouse)",
        "trigger_key": "TETİK TUŞU",
        "tolerance": "TOLERANS",
        "sound_effects": "SES EFEKTLERİ",
        "debug_mode": "DEBUG MODU",
        "factory_reset": "FABRİKA AYARLARI",
        "test_input": "TEST GİRİŞİ (INPUT)",
        "delay_settings": "GECİKME AYARLARI",
        "exit": "ÇIKIŞ",
        "language": "DİL / LANGUAGE",
        "on": "AÇIK",
        "off": "KAPALI",
        "bot_active": "Bot aktif.",
        "bot_paused": "Bot duraklatıldı.",
        "color_picker_instr": "Mouse imlecini hedef rengin üzerine getirin ve 'S' tuşuna basın.\nİptal için 'ESC' basın.",
        "color_selected": "Yeni Hedef: ",
        "color_cancel": "Renk seçimi iptal edildi.",
        "tol_current": "Mevcut Tolerans: ",
        "tol_input": "Yeni Tolerans Değeri (0-50): ",
        "tol_updated": "Tolerans güncellendi: ",
        "fov_current": "Mevcut FOV: ",
        "fov_input": "Yeni FOV Değeri (1-30): ",
        "fov_updated": "FOV güncellendi: ",
        "invalid_val": "Geçersiz değer!",
        "key_changed": "Tetik Tuşu Değiştirildi: ",
        "delay_menu_title": "--- PERFORMANS & GECİKME ---",
        "delay_1": "1. SÜPER DÜŞÜK (Riskli) | Delay: ~0s",
        "delay_2": "2. DÜŞÜK (Hızlı)       | Delay: 0.01-0.03s",
        "delay_3": "3. ORTA  (Varsayılan)   | Delay: 0.02-0.05s",
        "delay_4": "4. YÜKSEK (Yavaş)      | Delay: 0.05-0.10s",
        "perf_mode": "5. PERFORMANS MODU",
        "priority_mode": "6. İŞLEM ÖNCELİĞİ",
        "language_mode": "7. DİL / LANGUAGE",
        "current_delay": "Gecikme:",
        "current_perf": "Mod:",
        "current_prio": "Öncelik:",
        "mode_selected": "Ayar güncellendi:",
        "test_start": "Giriş Testi Başlatılıyor (3 saniye)...",
        "test_sent": "Sinyal Gönderildi!",
        "scan_start": "Tarama döngüsü başladı...",
        "detected": "TESPİT EDİLDİ!",
        "warning_admin": "UYARI: Script yönetici yetkileri olmadan oyunlarda çalışmayabilir.",
        "game_hint": "İPUCU: 'Realtime' önceliği sistem donmalarına neden olabilir.",
        "hints": [
            "🎮  Oyun içi tetik tuşunu '{trig}' olarak ayarla.",
            "⚡  İşlem Önceliği: {prio}  |  Performans Modu: {p_mode}",
            "🔊  Ses: {snd}  |  FOV: {fov}px  |  Tolerans: {tol}",
            "🎨  Hedef Renk: {rgb}  |  Tetik: {trig}",
        ],
        "contact": "🔗  İletişim / Destek:",
    },
    "EN": {
        "status_active": "ACTIVE",
        "status_passive": "PASSIVE",
        "target": "TARGET",
        "fov": "FOV",
        "start_stop": "START / STOP",
        "define_color": "DEFINE COLOR (Mouse)",
        "trigger_key": "TRIGGER KEY",
        "tolerance": "TOLERANCE",
        "sound_effects": "SOUND EFFECTS",
        "debug_mode": "DEBUG MODE",
        "factory_reset": "FACTORY RESET",
        "test_input": "TEST INPUT",
        "delay_settings": "DELAY SETTINGS",
        "exit": "EXIT",
        "language": "LANGUAGE / DİL",
        "on": "ON",
        "off": "OFF",
        "bot_active": "Bot active.",
        "bot_paused": "Bot paused.",
        "color_picker_instr": "Hover over target color and press 'S'.\nPress 'ESC' to cancel.",
        "color_selected": "New Target: ",
        "color_cancel": "Color selection cancelled.",
        "tol_current": "Current Tolerance: ",
        "tol_input": "New Tolerance (0-50): ",
        "tol_updated": "Tolerance updated: ",
        "fov_current": "Current FOV: ",
        "fov_input": "New FOV (1-30): ",
        "fov_updated": "FOV updated: ",
        "invalid_val": "Invalid value!",
        "key_changed": "Trigger Key Changed: ",
        "delay_menu_title": "--- PERFORMANCE & DELAY ---",
        "delay_1": "1. SUPER LOW (Risky)   | Delay: ~0s",
        "delay_2": "2. LOW (Fast)          | Delay: 0.01-0.03s",
        "delay_3": "3. MEDIUM (Default)    | Delay: 0.02-0.05s",
        "delay_4": "4. HIGH (Slow)         | Delay: 0.05-0.10s",
        "perf_mode": "5. PERFORMANCE MODE",
        "priority_mode": "6. PROCESS PRIORITY",
        "language_mode": "7. LANGUAGE / DİL",
        "current_delay": "Delay:",
        "current_perf": "Mode:",
        "current_prio": "Priority:",
        "mode_selected": "Setting updated:",
        "test_start": "Starting Input Test (3 seconds)...",
        "test_sent": "Signal Sent!",
        "scan_start": "Scanning loop started...",
        "detected": "DETECTED!",
        "warning_admin": "WARNING: Script may not work in games without Admin privileges.",
        "game_hint": "HINT: 'Realtime' priority may cause system freezes.",
        "hints": [
            "🎮  Set your in-game trigger key to '{trig}' for best results.",
            "⚡  Process Priority: {prio}  |  Performance Mode: {p_mode}",
            "🔊  Sound: {snd}  |  FOV: {fov}px  |  Tolerance: {tol}",
            "🎨  Target Color: {rgb}  |  Trigger: {trig}",
        ],
        "contact": "🔗  Contact / Support:",
    }
}


class ColorBot:
    def __init__(self):
        self.active = False
        self.running = True
        self.debug_mode = False
        self.config = self.load_config()
        
        self.debug_buffer = [] # Store last 5 debug messages
        self._hint_index = 0   # For rotating bottom hints
        self._last_hint_time = time.time()  # For 10-second auto-rotate
        self._anim_frame = 0   # For ASCII art color animation
        self._submenu_active = False  # Blocks rotator while sub-menu is open
        self._render_lock = threading.Lock()  # Prevents concurrent renders
        
        # Set Priority
        self.set_priority()
        
        # Initial Center Calculation
        self.update_dimensions()

    def set_priority(self):
        try:
            pid = ctypes.windll.kernel32.GetCurrentProcessId()
            # PROCESS_SET_INFORMATION (0x0200) | PROCESS_QUERY_INFORMATION (0x0400)
            handle = ctypes.windll.kernel32.OpenProcess(0x0200 | 0x0400, False, pid)
            if not handle: return

            mode = self.config.get("process_priority", "high")
            priority = 0x00000080 # HIGH_PRIORITY_CLASS
            
            if mode == "realtime":
                priority = 0x00000100 # REALTIME_PRIORITY_CLASS
            elif mode == "normal":
                priority = 0x00000020 # NORMAL_PRIORITY_CLASS
            
            ctypes.windll.kernel32.SetPriorityClass(handle, priority)
            ctypes.windll.kernel32.CloseHandle(handle)
            if self.debug_mode:
                self.log_debug(f"Priority: {mode.upper()}")
        except Exception as e:
            if self.debug_mode: self.log_debug(f"Priority Error: {e}")

    def tr(self, key):
        lang = self.config.get("language") or "EN"  # Default to EN if not set
        return LOCALIZATION.get(lang, LOCALIZATION["EN"]).get(key, key)

    def update_dimensions(self):
        with mss.mss() as sct:
            mon = sct.monitors[1]
            self.center_x = mon["left"] + mon["width"] // 2
            self.center_y = mon["top"] + mon["height"] // 2
            self.monitor = {"top": self.center_y, "left": self.center_x, "width": 1, "height": 1}
        if self.debug_mode:
            self.log_debug(f"Resolution Updated: Center({self.center_x}, {self.center_y})")

    def log_debug(self, msg):
        timestamp = datetime.now().strftime('%H:%M:%S')
        formatted_msg = f"[{timestamp}] {msg}"
        self.debug_buffer.append(formatted_msg)
        if len(self.debug_buffer) > 8: # Keep last 8 lines
            self.debug_buffer.pop(0)
        self.print_menu()

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    cfg = json.load(f)
                    # Migration: Ensure all DEFAULT keys exist in loaded config
                    for k, v in DEFAULT_CONFIG.items():
                        if k not in cfg:
                            cfg[k] = v
                    return cfg
            except:
                print("Config could not be loaded, using defaults.")
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump(self.config, f, indent=4)
        print("\n[BİLGİ] Ayarlar kaydedildi!")
        self.beep(800, 100)

    def beep(self, freq, duration):
        if self.config["sound_enabled"]:
            winsound.Beep(freq, duration)

    def is_color_match(self, r, g, b):
        tr, tg, tb = self.config["target_rgb"]
        tol = self.config["tolerance"]
        return (abs(r - tr) <= tol and 
                abs(g - tg) <= tol and 
                abs(b - tb) <= tol)

    def reset_to_defaults(self):
        self.config = DEFAULT_CONFIG.copy()
        self.save_config()
        print(f"\n[BİLGİ] {self.tr('bot_paused') if not self.active else self.tr('bot_active')}") # Generic info
        self.beep(400, 300)
        self.print_menu()

    def trigger_action(self):
        key = self.config["trigger_key"]
        
        if self.debug_mode:
             self.log_debug(f"Triggering: {key}")
        
        # Calculate hold time (randomized)
        duration = random.uniform(
            self.config.get("duration_min", 0.10),
            self.config.get("duration_max", 0.15)
        )

        try:
            if key == "k":
                # Interception Key Press
                interception.press('k', presses=1, interval=duration)
                
            elif key == "left_click":
                 interception.mouse_down("left")
                 time.sleep(duration)
                 interception.mouse_up("left")
                 
            elif key == "right_click":
                 interception.mouse_down("right")
                 time.sleep(duration)
                 interception.mouse_up("right")
        except Exception as e:
            if self.debug_mode:
                self.log_debug(f"Interception Error: {e}")
            # Fallback (optional, but requested to switch to Interception)
            pass

    def test_input(self):
        self._submenu_active = True
        try:
            print(f"\n[TEST] {self.tr('test_start')}")
            print(f"{self.tr('target')}: {self.config['trigger_key']}")
            print(f"Driver: INTERCEPTION")
            self.beep(1000, 100)
            time.sleep(1)
            self.beep(1000, 100)
            time.sleep(1)
            self.beep(2000, 500)
            print(f"[TEST] {self.tr('test_sent')}")
            self.trigger_action()
        finally:
            self._submenu_active = False
        self.print_menu()

    def scan_loop(self):
        # self.log_debug(self.tr('scan_start'))
        with mss.mss() as sct:
            while self.running:
                try:
                    if self.active:
                        # loop_start = time.perf_counter() # Removed for max speed
                        
                        # Area Scanning (Dynamic FOV)
                        scan_size = self.config.get("fov", 5)
                        offset = scan_size // 2
                        
                        box = {
                            "top": self.center_y - offset, 
                            "left": self.center_x - offset, 
                            "width": scan_size, 
                            "height": scan_size
                        }
                        
                        img = sct.grab(box)
                        
                        found = False
                        
                        # Optimized pixel loop
                        for y in range(scan_size):
                            for x in range(scan_size):
                                r, g, b = img.pixel(x, y)
                                if self.is_color_match(r, g, b):
                                    found = True
                                    break
                            if found: break
                        
                        if found:
                            self.trigger_action()
                            
                            if self.debug_mode:
                                self.log_debug(f"{self.tr('detected')}")
                                # Audio feedback for debug
                                winsound.Beep(1500, 50) 
                            
                            # Refractory period - User Configured
                            d_min = self.config.get("delay_min", 0.02)
                            d_max = self.config.get("delay_max", 0.05)
                            time.sleep(random.uniform(d_min, d_max))
                        
                        # Performance Step (Dynamic Sleep)
                        perf_mode = self.config.get("performance_mode", "normal")
                        if perf_mode == "ultra":
                            pass # No sleep, max CPU usage
                        elif perf_mode == "high":
                            time.sleep(0.001)
                        else: # normal
                            time.sleep(0.005)

                        if self.debug_mode: 
                            # Show center pixel for reference in debug (occasionally)
                            if random.random() < 0.05:
                                # cr, cg, cb = img.pixel(offset, offset)
                                # self.log_debug(f"Center: ({cr},{cg},{cb})")
                                pass

                        ctypes.windll.kernel32.SetConsoleTitleW(f"2xyColorBot [AÇIK] - {perf_mode.upper()}")
                    else:
                        ctypes.windll.kernel32.SetConsoleTitleW(f"2xyColorBot [KAPALI] - Hazır")
                        time.sleep(0.1)
                except Exception as e:
                    # Silently ignore grab errors to prevent console spam in game
                    pass

    def toggle_active(self):
        self.active = not self.active
        # Recalculate dimensions on activation to fix resolution bugs
        if self.active:
            self.update_dimensions()
            self.beep(1000, 200)
        else:
            self.beep(500, 200)
        self.print_menu()

    def pick_color(self):
        self._submenu_active = True
        try:
            print(f"\n[COLOR] {self.tr('color_picker_instr')}")
            while True:
                if keyboard.is_pressed('s'):
                    with mss.mss() as sct:
                        pt = ctypes.wintypes.POINT()
                        ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
                        box = {"top": pt.y, "left": pt.x, "width": 1, "height": 1}
                        img = sct.grab(box)
                        r, g, b = img.pixel(0, 0)
                        self.config["target_rgb"] = [r, g, b]
                        print(f"\n{self.tr('color_selected')} ({r}, {g}, {b})")
                        self.beep(1200, 100)
                        self.save_config()
                        break
                if keyboard.is_pressed('esc'):
                    print(f"\n{self.tr('color_cancel')}")
                    break
                time.sleep(0.05)
        finally:
            self._submenu_active = False
        self.print_menu()

    def set_tolerance(self):
        self._submenu_active = True
        try:
            print(f"\n{self.tr('tol_current')} {self.config['tolerance']}")
            try:
                val = int(input(f"{self.tr('tol_input')}"))
                self.config["tolerance"] = max(0, min(50, val))
                print(f"{self.tr('tol_updated')} {self.config['tolerance']}")
                self.save_config()
            except ValueError:
                print(f"{self.tr('invalid_val')}")
        finally:
            self._submenu_active = False
        self.print_menu()

    def set_fov(self):
        self._submenu_active = True
        try:
            print(f"\n{self.tr('fov_current')} {self.config.get('fov', 5)}")
            try:
                val = int(input(f"{self.tr('fov_input')}"))
                self.config["fov"] = max(1, min(30, val))
                print(f"{self.tr('fov_updated')} {self.config['fov']}")
                self.save_config()
            except ValueError:
                print(f"{self.tr('invalid_val')}")
        finally:
            self._submenu_active = False
        self.print_menu()

    def toggle_sound(self):
        self.config["sound_enabled"] = not self.config["sound_enabled"]
        # print(f"\nSesler: {'AÇIK' if self.config['sound_enabled'] else 'KAPALI'}")
        self.save_config()
        self.print_menu()

    def toggle_debug(self):
        self.debug_mode = not self.debug_mode
        self.beep(1000 if self.debug_mode else 500, 100)
        self.print_menu()
        
    def cycle_trigger_key(self):
        keys = ["k", "left_click", "right_click"]
        current_idx = keys.index(self.config.get("trigger_key", "k"))
        next_idx = (current_idx + 1) % len(keys)
        self.config["trigger_key"] = keys[next_idx]
        print(f"\n{self.tr('key_changed')} {self.config['trigger_key']}")
        self.save_config()
        self.print_menu()

    def cycle_language(self):
        langs = ["TR", "EN"]
        current = self.config.get("language", "TR")
        next_lang = langs[(langs.index(current) + 1) % len(langs)]
        self.config["language"] = next_lang
        self.save_config()
        self.print_menu()

    def set_delays(self):
        self._submenu_active = True
        try:
            print(f"\n{Fore.CYAN}{self.tr('delay_menu_title')}{Style.RESET_ALL}")
            p_mode = self.config.get("performance_mode", "normal").upper()
            p_prio = self.config.get("process_priority", "high").upper()
            print(f"{self.tr('current_delay')} {self.config.get('delay_min')}s-{self.config.get('delay_max')}s | {self.tr('current_perf')} {p_mode} | {self.tr('current_prio')} {p_prio}")
            print("-" * 40)
            print(self.tr("delay_1"))
            print(self.tr("delay_2"))
            print(self.tr("delay_3"))
            print(self.tr("delay_4"))
            print(f"{self.tr('perf_mode')}")
            print(f"{self.tr('priority_mode')}")
            print(f"{self.tr('language_mode')}")
            try:
                choice = input(f"{self.tr('target')}: ")
                name = ""
                if choice == '1':
                    self.config["delay_min"] = 0.00; self.config["delay_max"] = 0.005
                    self.config["duration_min"] = 0.01; self.config["duration_max"] = 0.03
                    name = "SÜPER DÜŞÜK (DELAY)"
                elif choice == '2':
                    self.config["delay_min"] = 0.01; self.config["delay_max"] = 0.03
                    self.config["duration_min"] = 0.05; self.config["duration_max"] = 0.08
                    name = "LOW (DELAY)"
                elif choice == '3':
                    self.config["delay_min"] = 0.02; self.config["delay_max"] = 0.05
                    self.config["duration_min"] = 0.10; self.config["duration_max"] = 0.15
                    name = "MEDIUM (DELAY)"
                elif choice == '4':
                    self.config["delay_min"] = 0.05; self.config["delay_max"] = 0.10
                    self.config["duration_min"] = 0.20; self.config["duration_max"] = 0.30
                    name = "HIGH (DELAY)"
                elif choice == '5':
                    modes = ["normal", "high", "ultra"]
                    curr = self.config.get("performance_mode", "normal")
                    nxt = modes[(modes.index(curr) + 1) % len(modes)]
                    self.config["performance_mode"] = nxt
                    name = f"PERF MODE: {nxt.upper()}"
                elif choice == '6':
                    prios = ["normal", "high", "realtime"]
                    curr = self.config.get("process_priority", "high")
                    nxt = prios[(prios.index(curr) + 1) % len(prios)]
                    self.config["process_priority"] = nxt
                    self.set_priority()
                    name = f"PRIORITY: {nxt.upper()}"
                elif choice == '7':
                    self._submenu_active = False
                    self.cycle_language()
                    return
                else:
                    print(f"{Fore.RED}{self.tr('invalid_val')}{Style.RESET_ALL}")
                    return
                if name:
                    print(f"{Fore.GREEN}{self.tr('mode_selected')} {name}{Style.RESET_ALL}")
                    self.save_config()
            except ValueError:
                print(f"{Fore.RED}Error!{Style.RESET_ALL}")
        finally:
            self._submenu_active = False
        self.print_menu()

    def print_menu(self):
        # Don't render while a sub-menu is active (prevents overwrite)
        if self._submenu_active:
            return
        with self._render_lock:
            # --- ASCII art color animation (cycles each frame) ---
            anim_colors = [
                Fore.MAGENTA + Style.BRIGHT,
                Fore.CYAN    + Style.BRIGHT,
                Fore.BLUE    + Style.BRIGHT,
                Fore.MAGENTA + Style.NORMAL,
                Fore.WHITE   + Style.BRIGHT,
                Fore.CYAN    + Style.NORMAL,
            ]
            art_color = anim_colors[self._anim_frame % len(anim_colors)]
            self._anim_frame += 1

            # --- Build entire frame in memory (no flicker) ---
            lines = []
            W  = Fore.WHITE
            R  = Style.RESET_ALL
            C  = Fore.CYAN
            M  = Fore.MAGENTA
            G  = Fore.GREEN
            RE = Fore.RED
            Y  = Fore.YELLOW
            B  = Fore.BLUE

            lines.append(art_color)
            lines.append(r"""
   ██████╗ ██╗  ██╗██╗   ██╗     ██████╗ ██████╗ ██╗      ██████╗ ██████╗ ██████╗  ██████╗ ████████╗
   ╚════██╗╚██╗██╔╝╚██╗ ██╔╝    ██╔════╝██╔═══██╗██╔╝     ██╔═══██╗██╔══██╗██╔══██╗██╔═══██╗╚══██╔══╝
    █████╔╝ ╚███╔╝  ╚████╔╝     ██║     ██║   ██║██║      ██║   ██║██████╔╝██████╔╝██║   ██║   ██║   
   ██╔═══╝  ██╔██╗   ╚██╔╝      ██║     ██║   ██║██║      ██║   ██║██╔══██╗██╔══██╗██║   ██║   ██║   
   ███████╗██╔╝ ██╗   ██║       ╚██████╗╚██████╔╝███████╗╚██████╔╝██║  ██║██████╔╝╚██████╔╝   ██║   
   ╚══════╝╚═╝  ╚═╝   ╚═╝        ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═════╝  ╚═════╝    ╚═╝   """)
            lines.append(R)

            # Status line
            s_color = G if self.active else RE
            s_text  = self.tr("status_active") if self.active else self.tr("status_passive")
            lines.append(f"{W}════════════════════════════════════════════════════════════{R}")
            lines.append(f" {self.tr('status_active')}: {s_color}{s_text}{R} | {self.tr('target')}: {M}{self.config['target_rgb']}{R} | {self.tr('fov')}: {self.config.get('fov', 5)}")
            lines.append(f"{W}════════════════════════════════════════════════════════════{R}")

            # Menu
            lines.append(f"[F1]  {Y}{self.tr('start_stop')}{R}")
            lines.append(f"[F2]  {self.tr('define_color'):<25} {C}{self.config['target_rgb']}{R}")
            lines.append(f"[F3]  {self.tr('trigger_key'):<25} {C}{self.config['trigger_key']}{R}")
            lines.append(f"[F4]  {self.tr('tolerance'):<25} {C}{self.config['tolerance']}{R}")
            lines.append(f"[F5]  {self.tr('sound_effects'):<25} {C}{self.tr('on') if self.config['sound_enabled'] else self.tr('off')}{R}")
            lines.append(f"[F6]  {self.tr('debug_mode'):<25} {C}{self.tr('on') if self.debug_mode else self.tr('off')}{R}")
            lines.append(f"[F7]  {self.tr('factory_reset')}")
            lines.append(f"[F8]  {self.tr('fov'):<25} {C}{self.config.get('fov', 5)}{R}")
            lines.append(f"[F9]  {self.tr('test_input')}")
            lines.append(f"[F12] {self.tr('delay_menu_title').replace('--- ', '').replace(' ---', '')}")
            lines.append(f"[F10] {self.tr('exit')}")
            lines.append(f"{W}────────────────────────────────────────────────────────────{R}")

            # --- Rotating hint messages (language-aware) ---
            trig   = self.config.get('trigger_key', 'k').upper()
            prio   = self.config.get('process_priority', 'high').upper()
            p_mode = self.config.get('performance_mode', 'normal').upper()
            snd    = self.tr('on') if self.config['sound_enabled'] else self.tr('off')
            fov    = self.config.get('fov', 5)
            tol    = self.config.get('tolerance', 50)
            rgb    = self.config['target_rgb']

            lang = self.config.get('language') or 'EN'
            hint_templates = LOCALIZATION.get(lang, LOCALIZATION['EN']).get('hints', [])

            now = time.time()
            if now - self._last_hint_time >= 10:
                self._hint_index += 1
                self._last_hint_time = now

            raw  = hint_templates[self._hint_index % len(hint_templates)]
            hint = raw.format(trig=trig, prio=prio, p_mode=p_mode,
                              snd=snd, fov=fov, tol=tol, rgb=rgb)
            lines.append(f"{C}  {hint}{R}")
            lines.append(f"{W}────────────────────────────────────────────────────────────{R}")

            contact_label = self.tr('contact')
            lines.append(f"{M}  {contact_label} {B}https://solo.to/talhates{R}")
            lines.append("")

            # Rolling Debug Log
            if self.debug_mode and self.debug_buffer:
                lines.append(f"{M}--- DEBUG LOG (LAST 8) ---{R}")
                for msg in self.debug_buffer:
                    lines.append(msg)

            # ---- Flicker-free render: move cursor to home, overwrite ----
            frame = "\n".join(lines) + "\n"
            sys.stdout.write("\033[H\033[J")
            sys.stdout.write(frame)
            sys.stdout.flush()

    def start(self):
        # --- First-launch language selection ---
        if not self.config.get("language"):
            os.system('cls')
            print(f"{Fore.MAGENTA}{Style.BRIGHT}")
            print(r"""
   ██████╗ ██╗  ██╗██╗   ██╗     ██████╗ ██████╗ ██╗      ██████╗ ██████╗ ██████╗  ██████╗ ████████╗
   ╚════██╗╚██╗██╔╝╚██╗ ██╔╝    ██╔════╝██╔═══██╗██╔╝     ██╔═══██╗██╔══██╗██╔══██╗██╔═══██╗╚══██╔══╝
    █████╔╝ ╚███╔╝  ╚████╔╝     ██║     ██║   ██║██║      ██║   ██║██████╔╝██████╔╝██║   ██║   ██║   
   ██╔═══╝  ██╔██╗   ╚██╔╝      ██║     ██║   ██║██║      ██║   ██║██╔══██╗██╔══██╗██║   ██║   ██║   
   ███████╗██╔╝ ██╗   ██║       ╚██████╗╚██████╔╝███████╗╚██████╔╝██║  ██║██████╔╝╚██████╔╝   ██║   
   ╚══════╝╚═╝  ╚═╝   ╚═╝        ╚═════╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═════╝  ╚═════╝    ╚═╝   
            """)
            print(f"{Style.RESET_ALL}")
            print(f"{Fore.WHITE}════════════════════════════════════════════════════════════")
            print(f"  Welcome! Please select your language / Lütfen dil seçin:")
            print(f"════════════════════════════════════════════════════════════{Style.RESET_ALL}")
            print(f"  {Fore.CYAN}[1]{Style.RESET_ALL}  English")
            print(f"  {Fore.CYAN}[2]{Style.RESET_ALL}  Türkçe")
            print(f"{Fore.WHITE}════════════════════════════════════════════════════════════{Style.RESET_ALL}")
            while True:
                choice = input("  Your choice / Seçiminiz [1/2]: ").strip()
                if choice == '1':
                    self.config["language"] = "EN"
                    break
                elif choice == '2':
                    self.config["language"] = "TR"
                    break
                else:
                    print(f"  {Fore.RED}Invalid choice. Please enter 1 or 2.{Style.RESET_ALL}")
            self.save_config()

        self.print_menu()
        
        # Start scanning in background logic
        t = threading.Thread(target=self.scan_loop)
        t.daemon = True
        t.start()

        # 10-second hint rotator thread
        def _hint_rotator():
            while self.running:
                time.sleep(10)
                if self.running and not self._submenu_active:
                    self.print_menu()
        hr = threading.Thread(target=_hint_rotator)
        hr.daemon = True
        hr.start()

        # Keyboard hooks
        keyboard.add_hotkey('f1', self.toggle_active)
        keyboard.add_hotkey('f2', self.pick_color)
        keyboard.add_hotkey('f3', self.cycle_trigger_key)
        keyboard.add_hotkey('f4', self.set_tolerance)
        keyboard.add_hotkey('f5', self.toggle_sound)
        keyboard.add_hotkey('f6', self.toggle_debug)
        keyboard.add_hotkey('f7', self.reset_to_defaults)
        keyboard.add_hotkey('f8', self.set_fov)
        keyboard.add_hotkey('f9', self.test_input)
        # keyboard.add_hotkey('f11', self.cycle_language) # Removed to prevent conflict
        keyboard.add_hotkey('f12', self.set_delays)
        keyboard.add_hotkey('f10', lambda: setattr(self, 'running', False))
        
        keyboard.wait('f10')
        print("Çıkış yapılıyor...")
        self.running = False
        time.sleep(0.5)

if __name__ == "__main__":
    try:
        # Enable ANSI escape codes (prevents flicker from cls)
        _enable_ansi()

        # Clear screen once at startup cleanly
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()

        # High DPI Awareness
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except: pass

        if not ctypes.windll.shell32.IsUserAnAdmin():
            print("UYARI / WARNING: Script ADMIN yetkisi olmadan çalışmayabilir / may not work without Admin rights.")
            time.sleep(2)

        bot = ColorBot()
        bot.start()
    except Exception as e:
        print(f"Hata oluştu: {e}")
        input("Çıkmak için Enter'a basın...")
