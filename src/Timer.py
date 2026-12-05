from machine import Pin, I2C, ADC
from ssd1306 import SSD1306_I2C
import time
from piotimer import Piotimer
from fifo import Fifo

import ujson



class Timer:
    
    """ Why did i make this class? I couldn't figure out another way
        this turned out to be the best, it works! """
    def __init__(self):
        self.ms = 0  # in milliseconds
        self.timer = Piotimer(freq=1000, mode=Piotimer.PERIODIC, callback=self.pioticks)

    def pioticks(self, t):
        """Callback function that increments the millisecond counter every time the timer triggers."""
        self.ms += 1

    def pioticks_ms(self):
        """Returns the current value of milliseconds since the timer started."""
        return self.ms

    def pioticks_diff(self, current, previous):
        """Returns the difference between two time values, handling overflow correctly. Same as the time"""
        return (current - previous)
    
    def cleanup(self):
        self.timer.deinit()
        
