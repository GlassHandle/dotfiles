"""Audio envelopes, bass onset detector and interruptible mode transitions."""
import math
from array import array
from common import BINS, MODES

class Engine:
    def __init__(self):
        self.levels = array('f',[0.0])*BINS
        self.weights = [0.0]*len(MODES)
        self.start_weights = self.weights.copy()
        self.history = bytearray(BINS*256)
        self.head = 0
        self.mode = None
        self.reveal = self.age = self.energy = self.bass = self.floor = 0.0
        self.beat_age = 10.0
        self.transition_age = 0.0
        self.rain_time = 0.0

    def step(self,data,c,dt):
        dt = min(max(dt,0.001),0.15)
        self.age += dt
        self.reveal = max(0.0,min(1.0,self.reveal+(dt/0.32 if c['visible'] else -dt/0.26)))
        if self.mode != c['mode']:
            self.start_weights = self.weights.copy()
            self.transition_age = 10 if self.mode is None else 0
            self.mode = c['mode']
        self.transition_age += dt
        w = min(1.0,self.transition_age*1000/c['transition'])
        w = w*w*(3-2*w)
        for i,m in enumerate(MODES):
            self.weights[i] = self.start_weights[i]*(1-w)+(w if m==self.mode else 0)
        self.beat_age += dt
        gain,boost = c['sensitivity']/255,c['bass']-1
        k = c['smoothing']*0.5
        up = 1-math.exp(-dt*1000/c['attack'])
        down = 1-math.exp(-dt*1000/c['decay'])
        low = 0
        for i,value in enumerate(data):
            raw = value*(1-2*k) + k*(data[max(i-1,0)]+data[min(i+1,BINS-1)])
            target = min(1.0,raw*gain*(1+boost*max(0,1-i/34)))
            if i<23:
                low += target
            old = self.levels[i]
            self.levels[i] = old + (target-old)*(up if target>old else down)
        self.head = (self.head+1) % 256
        offset = self.head*BINS
        self.history[offset:offset+BINS] = bytes(round(x*255) for x in self.levels)
        self.energy = sum(self.levels)/BINS
        low /= 23
        if low > max(0.115,self.floor*1.34) and low>self.bass+0.024 and self.beat_age>0.24:
            self.beat_age = 0
        self.floor += (low-self.floor)*(1-math.exp(-dt/0.52))
        self.bass += (low-self.bass)*(1-math.exp(-dt/0.075))
        self.rain_time += dt*(0.42+2.2*self.energy+0.8*self.bass)

    @property
    def expansion(self):
        return self.reveal*self.reveal*(3-2*self.reveal)
