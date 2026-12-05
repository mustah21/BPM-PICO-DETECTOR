from machine import Pin, ADC, I2C
from fifo import Fifo
from led import Led
import time


class Btn:
    def __init__(self, pin_nr):
        self.pin = Pin(pin_nr, Pin.IN, Pin.PULL_UP)
        self.fifo = Fifo(10)
        self.last_time = 0

        self.pin.irq(
            trigger=Pin.IRQ_FALLING,
            handler=self._handler
        )

    def _handler(self, pin):
        now = time.ticks_ms()

        # Debounce
        if time.ticks_diff(now, self.last_time) > 250:
            self.fifo.put(3)
            self.last_time = now
