"""Exercise the installed CAVA binary through an isolated stereo PCM FIFO."""
import os
from pathlib import Path
import math
import signal
import subprocess as sp
import sys
import tempfile
import time
import struct
import threading
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'home/.config/hypr/visualizer'))
from audio import CONFIG,BINS,Capture
from engine import Engine
from common import DEFAULTS

def tone(frequency):
    samples=bytearray()
    for i in range(44100):
        x=int(math.sin(i*frequency*math.tau/44100)*18000)
        samples.extend(struct.pack('<hh',x,x))
    return samples

def write():
    with fifo.open('wb',buffering=0) as stream:
        for signal in tones:
            for i in range(0,len(signal),1764):
                stream.write(signal[i:i+1764])
                time.sleep(.01)

tones=[tone(110),tone(3200)]
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    fifo=d/'source'
    os.mkfifo(fifo)
    config=d/'test.conf'
    config.write_text(CONFIG.replace('method = pipewire','method = fifo').replace('source = auto',
                      'source = '+str(fifo)+'\nsample_rate = 44100\nsample_bits = 16\nchannels = 2'))
    proc=sp.Popen(['cava','-p',str(config)],stdout=sp.PIPE,stderr=sp.PIPE,
                  env=dict(os.environ,XDG_CONFIG_HOME=tmp,HOME=tmp))
    thread=threading.Thread(target=write,daemon=True)
    thread.start()
    thread.join(4)
    proc.send_signal(signal.SIGTERM)
    try:
        data,err=proc.communicate(timeout=2)
    except sp.TimeoutExpired:
        proc.kill()
        data,err=proc.communicate()
    print('CAVA bytes',len(data),'stderr',err[:180])
    assert len(data)>=BINS*75 and len(data)%BINS==0
    cap=Capture.__new__(Capture)
    cap.pending=bytearray()
    cap.meter=bytearray(BINS)
    history=[]
    for i in range(0,len(data),BINS):
        cap.feed(data[i:i+37])
        cap.feed(data[i+37:i+BINS])
        assert cap.latest==cap.meter==data[i:i+BINS]
        history.append(cap.latest)
    def peak(frames):
        total=list(map(sum,zip(*frames)))
        return total.index(max(total))
    lo=peak(history[15:43])
    hi=peak(history[-36:-8])
    print('Low/high dominant bins',lo,hi)
    assert hi>lo+22
    e=Engine()
    beats=0
    for frame in history:
        e.step(frame,DEFAULTS,1/60)
        beats+=int(e.beat_age==0)
    print('Detected bass onsets',beats)
    assert beats
