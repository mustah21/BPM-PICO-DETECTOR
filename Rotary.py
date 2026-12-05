
from machine import Pin, I2C, ADC
from ssd1306 import SSD1306_I2C
import time
from piotimer import Piotimer
from fifo import Fifo
from Timer import Timer


class Rotary:
    def __init__(self, pin_a=10, pin_b=11, button_pin=12, debounce_ms=250):
        self.debounce_ms = debounce_ms
        self.last_time = time.ticks_ms()

        self.pin_a = Pin(pin_a, Pin.IN, Pin.PULL_UP)
        self.pin_b = Pin(pin_b, Pin.IN, Pin.PULL_UP)
        self.button = Pin(button_pin, Pin.IN, Pin.PULL_UP)
        self.fifo = Fifo(10, typecode="h")
        self.pin_a.irq(trigger=Pin.IRQ_FALLING, handler=self.handler, hard=True)

    def handler(self, pin):
        now = time.ticks_ms()
        if now - self.last_time < self.debounce_ms:
            return
        self.last_time = now
        a_val = self.pin_a.value()
        b_val = self.pin_b.value()

        if a_val == 0:
            direction = 1 if b_val == 0 else -1
            try:
                self.fifo.put(direction)
            except RuntimeError:
                self.fifo.get()
                self.fifo.put(direction)

    def read_rotation(self):
        if self.fifo.has_data():
            return self.fifo.get()
        return 0

    def pressed(self):
        return self.button.value() == 0
    
    
    def debounce_button(self, pin, delay=100):
        if pin.value() == 0:
            start_time = time.ticks_ms()
            while time.ticks_diff(self.last_time, start_time) < delay:
                if pin.value() == 1:
                    return False
            if pin.value() == 0:
                return True
        return False

