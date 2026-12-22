"""Logic and integration checks that require no live desktop."""
import colorsys
import os
from pathlib import Path
import json
import sys
import tempfile
import subprocess as sp
from unittest.mock import patch
from types import SimpleNamespace

project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project/'home/.config/hypr/visualizer'))
from common import *
from engine import Engine
from desktop import Surface,Desktop
import palette

swatches = ['#605473', '#67a7dd', '#808080']
desktop = SimpleNamespace(cache={'wall':swatches})
with patch.object(palette, 'source', return_value='wall'):
    auto = Desktop.gradient(desktop,'DP-1',DEFAULTS)
manual = Desktop.gradient(desktop,'DP-1',dict(colors=swatches))
assert manual == palette.rgb(swatches)
for before, after in zip(manual,auto):
    h,s,v = colorsys.rgb_to_hsv(*before)
    hue,sat,val = colorsys.rgb_to_hsv(*after)
    assert math.isclose(hue,h) and v < val <= 1
    assert (s < sat <= 1) if s else sat == 0
print('Automatic color boost, neutral grays and manual colors passed')

origin=dict(x=-1920,y=108)
def place(x,y,w,h):
    return placement(dict(x=x-1920,y=y+108,w=w,h=h),origin,1920,1080,174)
assert place(8,3,1904,31)==Placement('top',8,34,1904,174)
assert place(8,1046,1904,31)==Placement('bottom',8,872,1904,174)
assert place(6,14,42,1052)==Placement('left',48,14,174,1052)
assert place(1872,14,42,1052)==Placement('right',1698,14,174,1052)
assert place(0,0,0,0) is None
assert place(280,3,1360,33)==Placement('top',280,36,1360,174)
mock_layers={'DP-1':{'levels':{'1':[dict(namespace='glass-visualizer')],
           '2':[dict(namespace='waybar'),dict(namespace='waybar',alpha=0),
                dict(namespace='waybar')]}}}
assert len(list(bars(mock_layers,'DP-1')))==2
e=Engine()
f=bytes([135])*BINS
for _ in range(25):
    e.step(f,DEFAULTS,1/60)
assert e.expansion==1
for mode in MODES:
    for i in range(6):
        e.step(f,DEFAULTS|{'mode':mode},1/60)
        assert abs(sum(e.weights)-1)<1.e-6
assert sum(v>0 for v in e.weights)>1
for _ in range(40):
    e.step(f,DEFAULTS|{'mode':'ambient'},1/60)
assert e.weights[-1]==1
for _ in range(24):
    e.step(f,DEFAULTS|{'visible':False},1/60)
assert e.expansion==0
hidden=SimpleNamespace(engine=e,c={'visible':False})
assert Surface.frame(hidden,300.0,f) is None
print('Placement, multiple bars, interruptible crossfades and hidden frame suspension passed')

with tempfile.TemporaryDirectory() as tmp:
    home=Path(tmp)/'user'
    home.mkdir()
    env=dict(HOME=str(home),PATH='/usr/bin:/bin',XDG_RUNTIME_DIR=tmp,LANG='C.UTF-8')
    def run(*args,ok=True):
        p=sp.run(args,env=env,text=True,capture_output=True)
        assert (p.returncode==0)==ok,(args,p.stderr)
        return p.stdout
    run(project/'install.sh')
    cli=home/'.local/bin/glass-viz'
    run('rofi','-rasi-validate',home/'.config/hypr/visualizer/menu.rasi')
    assert DEFAULTS['mode']=='wave' and DEFAULTS['visible']
    assert json.loads(run(cli,'status'))['settings']==DEFAULTS
    run(cli,'set','bars','86','gravity','2','opacity','.6','fps','55')
    run(cli,'colors','#89dceb','4177ff','cba6f7')
    run(cli,'-m','DP-1','mode','rain')
    run(cli,'height','215','--monitor','DP-1')
    run(cli,'--monitor','DP-1','toggle')
    run(cli,'next')
    a=json.loads(run(cli,'status'))['settings']
    b=json.loads(run(cli,'status','-m','DP-1'))['settings']
    assert a['mode']=='mirrored' and a['height']==174 and a['bars']==86 and a['visible']
    assert b['mode']=='rain' and b['height']==215 and not b['visible'] and b['opacity']==.6
    run(cli,'fps','0',ok=False)
    run(cli,'colors','invalid',ok=False)
    run(cli,'mode','other',ok=False)
    run(cli,'reset','--monitor','DP-1')
    assert json.loads(run(cli,'status','-m','DP-1'))['settings']==a
    run(cli,'reset')
    assert json.loads(run(cli,'status'))['settings']==DEFAULTS
    print('Clean install, CLI persistence, invalid input and monitor overrides passed')
