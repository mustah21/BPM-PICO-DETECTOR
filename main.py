from machine import Pin, I2C
from ssd1306 import SSD1306_I2C
import time
from HeartBeatDetector import HeartbeatDetector
from HRVAnalyzer import HRVAnalyzer
from Rotary import Rotary


WIDTH = 128
HEIGHT = 64

# 8x8 icons, one byte per row
HEART = (0x00, 0x66, 0xFF, 0xFF, 0x7E, 0x3C, 0x18, 0x00)
CHART = (0x03, 0x03, 0x1B, 0x1B, 0xDB, 0xDB, 0xDB, 0xFF)
CLOCK = (0x3C, 0x42, 0x91, 0x91, 0x9D, 0x81, 0x42, 0x3C)


class Menusystem:
    def __init__(self):
        self.i2c = I2C(1, scl=Pin(15), sda=Pin(14), freq=400000)
        self.oled = SSD1306_I2C(WIDTH, HEIGHT, self.i2c)
        self.button_select = Pin(9, Pin.IN, Pin.PULL_UP)

        self.menu_items = ["Heart rate", "Analysis", "History"]
        self.icons = [HEART, CHART, CLOCK]
        self.current_index = 0

        self.detector = HeartbeatDetector()
        self.analyzer = HRVAnalyzer()
        self.rotary = Rotary()

    # ---------- drawing helpers ----------
    def draw_icon(self, icon, x, y, scale=1, color=1):
        for row, bits in enumerate(icon):
            for col in range(8):
                if bits & (0x80 >> col):
                    self.oled.fill_rect(x + col * scale, y + row * scale,
                                        scale, scale, color)

    def draw_title(self, title):
        self.oled.fill_rect(0, 0, WIDTH, 11, 1)
        self.oled.text(title, 4, 2, 0)

    def draw_wave(self, data, top=28, height=26):
        if len(data) < 2:
            return
        low = min(data)
        span = max(max(data) - low, 1)
        prev = None
        for x, v in enumerate(data):
            y = top + height - 1 - int((v - low) * (height - 1) / span)
            if prev is not None:
                self.oled.line(x - 1, prev, x, y, 1)
            prev = y

    # ---------- screens ----------
    def splash(self):
        for i in range(6):
            scale = 5 if i % 2 else 4
            self.oled.fill(0)
            self.draw_icon(HEART, 64 - 4 * scale, 24 - 4 * scale, scale)
            self.oled.text("Pulse Monitor", 12, 52)
            self.oled.show()
            time.sleep_ms(250)

    def show_menu(self):
        self.oled.fill(0)
        self.draw_title("MENU")
        for i, name in enumerate(self.menu_items):
            y = 15 + i * 16
            selected = i == self.current_index
            color = 0 if selected else 1
            if selected:
                self.oled.fill_rect(0, y - 3, WIDTH, 14, 1)
            self.draw_icon(self.icons[i], 6, y, 1, color)
            self.oled.text(name, 22, y, color)
        self.oled.show()

    def heart_rate_mode(self):
        d = self.detector
        d.reset()
        last_draw = beat_time = time.ticks_ms()

        while self.button_select.value() == 1:
            if d.detect_heartbeat():
                beat_time = time.ticks_ms()
            bpm = d.calculate_bpm()

            now = time.ticks_ms()
            if time.ticks_diff(now, last_draw) >= 100:
                last_draw = now
                big = time.ticks_diff(now, beat_time) < 200
                self.oled.fill(0)
                if big:
                    self.draw_icon(HEART, 0, 0, 3)
                else:
                    self.draw_icon(HEART, 4, 4, 2)
                self.oled.text("BPM: " + (str(bpm) if bpm else "--"), 36, 8)
                self.draw_wave(d.wave)
                self.oled.text("SW0: back", 28, 56)
                self.oled.show()

        d.stop()

    def analysis_mode(self):
        d = self.detector
        self.oled.fill(0)
        self.draw_title("ANALYSIS")
        self.draw_icon(CHART, 116, 2, 1, 0)

        if len(d.clean_ppi) >= 4:
            sdnn, rmssd, _ = self.analyzer.calculate_hrv(d.clean_ppi)
            self.analyzer.save_to_history(sdnn, rmssd, d.mean_ppi)

            self.oled.text("SDNN:  " + str(int(sdnn)), 0, 16)
            self.oled.text("RMSSD: " + str(int(rmssd)), 0, 28)
            self.oled.text("BPM:   " + str(int(60000 / d.mean_ppi)), 0, 40)
            self.oled.text("PPI:   " + str(int(d.mean_ppi)), 0, 52)
        else:
            self.draw_icon(HEART, 52, 18, 3)
            self.oled.text("Measure first", 12, 50)
        self.oled.show()

        while self.button_select.value() == 1:
            time.sleep_ms(20)

    def run(self):
        self.splash()
        self.show_menu()
        while True:
            rotation = self.rotary.read_rotation()
            if rotation:
                self.current_index = (self.current_index + rotation) % len(self.menu_items)
                self.show_menu()

            if self.rotary.pressed():
                selection = self.menu_items[self.current_index]
                if selection == "Heart rate":
                    self.heart_rate_mode()
                elif selection == "Analysis":
                    self.analysis_mode()
                elif selection == "History":
                    self.analyzer.show_history(self.oled)
                self.show_menu()


menu = Menusystem()
menu.run()