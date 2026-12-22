"""One unbuffered CAVA reader. No per-mode capture or config rewrites."""
from common import BINS,RUN
import os
import time
import subprocess
import mmap
import logging

CONFIG = f"""[general]
bars = {BINS}
framerate = 60
autosens = 1
sleep_timer = 0
lower_cutoff_freq = 40
upper_cutoff_freq = 16000

[input]
method = pipewire
source = auto

[output]
method = raw
raw_target = /dev/stdout
data_format = binary
bit_format = 8bit
channels = mono
mono_option = average

[smoothing]
noise_reduction = 28
"""

class Capture:
    def __init__(self, glib):
        self.glib = glib
        self.process = None
        self.stopped = False
        self.latest = bytes(BINS)
        self.last_data = 0
        self.pending = bytearray()
        self.failures = 0
        self.config = RUN/'cava.conf'
        self.config.write_text(CONFIG)
        with (RUN/'levels').open('a+b') as f:
            f.truncate(BINS)
            self.meter = mmap.mmap(f.fileno(),BINS)
        self.meter[:] = self.latest
        self.start()

    def start(self):
        if self.stopped:
            return False
        self.pending.clear()
        self.process = subprocess.Popen(['cava','-p',str(self.config)],stdout=subprocess.PIPE,
                                        stdin=subprocess.DEVNULL,bufsize=0)
        fd = self.process.stdout.fileno()
        os.set_blocking(fd,False)
        self.glib.io_add_watch(fd,self.glib.PRIORITY_DEFAULT,
                               self.glib.IO_IN | self.glib.IO_HUP | self.glib.IO_ERR,self.read)
        logging.info('CAVA pid %s',self.process.pid)
        return False

    def read(self,fd,condition):
        try:
            data = os.read(fd,65536)
        except BlockingIOError:
            return True
        if not data:
            self.process.stdout.close()
            self.process.wait()
            self.meter[:] = self.latest = bytes(BINS)
            self.failures = min(5,self.failures+1)
            logging.warning('CAVA exited (%s). Retrying capture.',self.process.returncode)
            self.glib.timeout_add_seconds(2**self.failures,self.start)
            return False
        self.feed(data)
        return True

    def feed(self,data):
        self.pending.extend(data)
        end = len(self.pending)//BINS*BINS
        if end:
            self.latest = bytes(self.pending[end-BINS:end])
            del self.pending[:end]
            self.meter[:] = self.latest
            self.last_data = time.monotonic()
            self.failures = 0

    def sample(self,now):
        return self.latest if now-self.last_data < 0.4 else bytes(BINS)

    def close(self):
        self.stopped = True
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.meter[:] = bytes(BINS)
        self.meter.close()
