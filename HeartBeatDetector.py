from machine import Pin, ADC
from piotimer import Piotimer
from fifo import Fifo
import time

SAMPLE_RATE = 250                    # Hz
SAMPLE_MS = 1000 // SAMPLE_RATE      # 4 ms per sample
WINDOW = 2 * SAMPLE_RATE             # new thresholds every 2 s


class HeartbeatDetector:

    def __init__(self, adc_pin=26, led_pin=22):
        self.adc = ADC(Pin(adc_pin))
        self.led = Pin(led_pin, Pin.OUT)     # change to your LED pin
        self.sample_timer = None
        self._clear()

    def _clear(self):
        # Raw samples and detected beat times
        self.samples = Fifo(250, typecode="H")
        self.timestamps_fifo = Fifo(30, typecode="l")

        # Signal processing
        self.filter_buffer = []
        self.sample_count = 0
        self.window_count = 0
        self.low = 65535
        self.high = 0
        self.threshold_on = None
        self.threshold_off = None
        self.wave = []

        # Beat detection
        self.beat = False
        self.last_peak_time = 0

        # Results
        self.bpm = 0
        self.prev_timestamp = None
        self.ppi_list = []
        self.clean_ppi = []
        self.mean_ppi = 0

    def reset(self):
        """Clear old data and start sampling."""
        self.stop()
        self._clear()
        self.sample_timer = Piotimer(freq=SAMPLE_RATE, callback=self.sample)

    def stop(self):
        """Stop sampling. Results are kept."""
        if self.sample_timer:
            self.sample_timer.deinit()
            self.sample_timer = None
        self.led.off()

    def sample(self, tmr):
        try:
            self.samples.put(self.adc.read_u16())
        except RuntimeError:
            pass                             # buffer full, drop sample

    def apply_filter(self, value):
        self.filter_buffer.append(value)
        if len(self.filter_buffer) > 4:
            self.filter_buffer.pop(0)
        return sum(self.filter_buffer) / len(self.filter_buffer)

    def update_threshold(self, value):
        self.low = min(self.low, value)
        self.high = max(self.high, value)
        self.window_count += 1

        if self.window_count >= WINDOW:
            amplitude = self.high - self.low
            self.threshold_on = self.low + 0.70 * amplitude
            self.threshold_off = self.low + 0.50 * amplitude
            self.low = 65535
            self.high = 0
            self.window_count = 0

    def detect_heartbeat(self):
        """Process all waiting samples. Returns True if a beat was found."""
        found = False

        while self.samples.has_data():
            value = self.apply_filter(self.samples.get())
            self.sample_count += 1
            now = self.sample_count * SAMPLE_MS
            self.update_threshold(value)
            
            if self.sample_count % 5 == 0:     # 50 points per second
                self.wave.append(value)
                if len(self.wave) > 128:
                    self.wave.pop(0)

            if self.threshold_on is None:
                continue

            if not self.beat and value > self.threshold_on:
                self.beat = True
                if self.last_peak_time == 0 or now - self.last_peak_time > 400:
                    self.last_peak_time = now
                    self.timestamps_fifo.put(now)
                    self.led.toggle()
                    found = True
            elif self.beat and value < self.threshold_off:
                self.beat = False

        return found

    def calculate_bpm(self, max_change=0.2, window=5):
        """Read new beats, remove artifacts and return the latest clean BPM."""
        new_data = False

        while self.timestamps_fifo.has_data():
            now = self.timestamps_fifo.get()
            if self.prev_timestamp is not None:
                ppi = time.ticks_diff(now, self.prev_timestamp)
                if 400 < ppi < 2000:
                    self.ppi_list.append(ppi)
                    if len(self.ppi_list) > 30:
                        self.ppi_list.pop(0)
                    new_data = True
            self.prev_timestamp = now

        if not new_data:
            return self.bpm

        global_median = sorted(self.ppi_list)[len(self.ppi_list) // 2]
        clean = []

        for p in self.ppi_list:
            # Seed with the global median, then follow the local median
            if clean:
                recent = sorted(clean[-window:])
                baseline = recent[len(recent) // 2]
            else:
                baseline = global_median

            if abs(p - baseline) <= max_change * baseline:
                clean.append(p)

        self.clean_ppi = clean
        self.mean_ppi = sum(clean) / len(clean)
        self.bpm = 60000 // clean[-1]
        return self.bpm