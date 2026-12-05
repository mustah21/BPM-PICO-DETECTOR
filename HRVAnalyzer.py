
from machine import Pin, I2C, ADC
from ssd1306 import SSD1306_I2C
import time
from piotimer import Piotimer
from fifo import Fifo
from HeartBeatDetector import HeartbeatDetector
from Timer import Timer
import ujson
from umqtt.simple import MQTTClient
from Rotary import Rotary

WIDTH = 128
HEIGHT = 64

    
    
class HRVAnalyzer:
    def __init__(self):
        self.bpm_list = [] 
        self.center_screen = 20
        self.rotary = Rotary()
        self.button_select = Pin(9, Pin.IN, Pin.PULL_UP)
        self.tmr = Timer()

    def calculate_hrv(self, ppi):
        if len(ppi) < 4:
            return 0, 0, 0

        mean_ppi = sum(ppi) / len(ppi)
        sdnn = (sum((x - mean_ppi) ** 2 for x in ppi) / (len(ppi) - 1)) ** 0.5
        diffs = [ppi[i+1] - ppi[i] for i in range(len(ppi) - 1)]
        rmssd = (sum(d * d for d in diffs) / len(diffs)) ** 0.5
        return sdnn, rmssd, mean_ppi

    def save_to_history(self, sdnn, rmssd, mean_ppi):
        if mean_ppi == 0:
            print("Not enough beats, nothing saved")
            return
        try:
            with open("history.txt", "a") as f:
                f.write("B:{:.0f} S:{:.0f} R:{:.0f}\n".format(60000 / mean_ppi, sdnn, rmssd))
            print("Saved")
        except OSError as e:
            print("Save failed:", e)

    def show_history(self, oled):
        while self.button_select.value() == 1:
            oled.fill(0)
            try:
                with open("history.txt", "r") as f:
                    lines = f.readlines()
                    oled.text("History:", 0, 0)
                    if lines:
                        for i in range(min(3, len(lines))):
                            oled.text(lines[-(i+1)].strip(), 0, 10 + (i*10))
                    else:
                        oled.text("No data yet.", 0, self.center_screen)
            except:
                oled.text("History error.", 0, self.center_screen)
            oled.show()
