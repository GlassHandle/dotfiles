"""Shared settings and geometry. Dimensions are logical Wayland pixels."""
from pathlib import Path
from dataclasses import dataclass
import json
import math
import os
import re
import socket
import tempfile

ROOT = Path(__file__).resolve().parent
SIGNATURE = os.getenv('HYPRLAND_INSTANCE_SIGNATURE','')
RUNTIME = Path(os.getenv('XDG_RUNTIME_DIR',f'/run/user/{os.getuid()}'))
RUN = RUNTIME / ('glass-viz-'+re.sub('[^a-zA-Z0-9_.-]', '_', os.getenv('WAYLAND_DISPLAY','default')))
STATE = Path.home()/'.local/state/glass-hypr/visualizer.json'
MODES = ('spectrum','wave','mirrored','particles','aurora','rain','pulse','digital','waterfall','ambient')
BINS = 128
# Height and spacing use logical pixels. Attack, decay and transition use milliseconds.
DEFAULTS = dict(mode='wave',visible=True,height=174,opacity=0.96,bars=112,spacing=3,
                sensitivity=1.25,attack=32,decay=280,smoothing=0.24,bass=1.15,
                fps=60,gravity=1.0,particle_decay=1.35,colors='auto',transition=420)
RANGES = dict(height=(20,2160),opacity=(0,1),bars=(4,256),spacing=(0,60),
              sensitivity=(0.05,8),attack=(1,1500),decay=(10,5000),smoothing=(0,1),
              bass=(0,5),fps=(10,120),gravity=(0.1,6),particle_decay=(0.1,8),transition=(60,2000))


def validate(key, value):
    if key in RANGES:
        low,high = RANGES[key]
        number = type(DEFAULTS[key])(value)
        if math.isfinite(number) and low <= number <= high:
            return number
    if key == 'mode' and value in MODES:
        return value
    if key == 'visible' and isinstance(value,bool):
        return value
    if key == 'colors':
        if value == 'auto':
            return value
        if isinstance(value,list) and 1 <= len(value) <= 3:
            if all(isinstance(v,str) and re.fullmatch('#?[a-fA-F0-9]{6}',v) for v in value):
                return ['#'+v.lstrip('#').lower() for v in value]
    raise ValueError(f'Invalid setting {key} = {value!r}')


def load():
    obj = {'default':{},'monitors':{}}
    if STATE.is_file():
        raw = json.loads(STATE.read_text())
        def checked(values):
            return {k:validate(k,v) for k,v in values.items()}
        obj['default'] = checked(raw.get('default',{}))
        obj['monitors'] = {m:checked(v) for m,v in raw.get('monitors',{}).items()}
    return obj


def settings(obj, monitor=None):
    return DEFAULTS | obj['default'] | obj['monitors'].get(monitor,{})


def save(obj):
    if STATE.is_symlink():
        raise ValueError('The visualizer settings file must not be a symlink')
    STATE.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    data = json.dumps(obj,indent=2,sort_keys=True)+'\n'
    if STATE.is_file() and STATE.read_text()==data:
        return
    with tempfile.TemporaryDirectory(dir=STATE.parent) as d:
        tmp = Path(d)/'settings'
        tmp.write_text(data)
        tmp.replace(STATE)


def query(name):
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as sock:
        sock.settimeout(0.6)
        sock.connect(str(RUNTIME/'hypr'/SIGNATURE/'.socket.sock'))
        sock.sendall(b'j/'+name.encode())
        with sock.makefile('rb') as f:
            return json.load(f)


@dataclass(frozen=True)
class Placement:
    edge: str
    x: int
    y: int
    w: int
    h: int


def placement(bar, monitor, width, height, depth):
    x = round(bar['x']-monitor['x'])
    y = round(bar['y']-monitor['y'])
    w,h = round(bar['w']),round(bar['h'])
    if w<=0 or h<=0:
        return None
    if not (-2 <= x < width and -2 <= y < height):
        x,y = round(bar['x']),round(bar['y'])
    if x+w<=0 or y+h<=0 or x>=width or y>=height:
        return None
    x2,y2 = min(width,x+w),min(height,y+h)
    x,y = max(0,x),max(0,y)
    if w>=h:
        if y <= height-y2:
            rect = Placement('top',x,y2,x2-x,min(depth,height-y2))
        else:
            d = min(depth,y)
            rect = Placement('bottom',x,y-d,x2-x,d)
    elif x <= width-x2:
        rect = Placement('left',x2,y,min(depth,width-x2),y2-y)
    else:
        d = min(depth,x)
        rect = Placement('right',x-d,y,d,y2-y)
    return rect if min(rect.w,rect.h)>0 else None


def bars(layers,name):
    levels = layers.get(name,{}).get('levels',{})
    for items in levels.values():
        for b in items:
            if b.get('namespace','').lower()=='waybar' and b.get('mapped',True) and b.get('alpha',1)>0:
                yield b
