"""Offscreen shader regression tests. No compositor or live audio required."""
from ctypes import CDLL,c_void_p as Ptr,c_int as Int,byref
from pathlib import Path
import math
import sys
import os

os.environ.setdefault('EGL_PLATFORM','surfaceless')
os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE','1')
os.environ.setdefault('MESA_SHADER_CACHE_DISABLE','true')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'home/.config/hypr/visualizer'))
import opengl as gl
from common import Placement,DEFAULTS,MODES,ROOT
from engine import Engine
from palette import rgb,BASE,vivid
egl=CDLL('libEGL.so.1')
def func(key,result,*args):
    f=getattr(egl,'egl'+key)
    f.argtypes,f.restype=args,result
    return f

def ints(*args):
    return (Int*len(args))(*args)

display=func('GetDisplay',Ptr,Ptr)(None)
assert func('Initialize',Int,Ptr,Ptr,Ptr)(display,None,None)
assert func('BindAPI',Int,Int)(0x30a2)
config=Ptr()
n=Int()
assert func('ChooseConfig',Int,Ptr,Ptr,Ptr,Int,Ptr)(display,ints(0x3033,1,0x3040,8,0x3021,8,0x3038),byref(config),1,byref(n)) and n.value
surf=func('CreatePbufferSurface',Ptr,Ptr,Ptr,Ptr)(display,config,ints(0x3057,384,0x3056,384,0x3038))
ctx=func('CreateContext',Ptr,Ptr,Ptr,Ptr,Ptr)(display,config,None,ints(0x3098,3,0x30fb,3,0x3038))
assert func('MakeCurrent',Int,Ptr,Ptr,Ptr,Ptr)(display,surf,surf,ctx)
print(gl.GetString(0x1f01))
gl.bind('ReadPixels',None,gl.I,gl.I,gl.I,gl.I,gl.U,gl.U,gl.P)
gpu=gl.Renderer()
e=Engine()
c=DEFAULTS|dict(bars=32,spacing=2)
for i in range(260):
    e.step(bytes(int(14+110*math.sin(k*.041+i*.021)**4+36*math.cos(.09*k+i*.11)**4) for k in range(128)),c,1/60)
e.beat_age=.33
def render(edge='top',w=384,h=144):
    gpu.draw(Placement(edge,0,0,w,h),1,e,c,[vivid(color) for color in rgb(BASE)])
    data=(gl.Byte*(4*w*h))()
    gl.ReadPixels(0,0,w,h,0x1908,0x1401,data)
    assert gl.GetError()==0
    return bytes(data)
def icon(buf,mode):
    import cairo
    data=bytearray().join(buf[i*1536:(i+1)*1536] for i in range(143,-1,-1))
    data[0::4],data[2::4]=data[2::4],data[0::4]
    src=cairo.ImageSurface.create_for_data(data,cairo.FORMAT_ARGB32,384,144)
    img=cairo.ImageSurface(cairo.FORMAT_ARGB32,128,48)
    cr=cairo.Context(img)
    cr.scale(1/3,1/3)
    cr.set_source_surface(src)
    cr.paint()
    (ROOT/'previews').mkdir(exist_ok=True)
    img.write_to_png(str(ROOT/'previews'/(mode+'.png')))
for i,mode in enumerate(MODES):
    e.weights=[float(i==j) for j in range(10)]
    data=render()
    alpha=data[3::4]
    assert max(alpha)>8 and min(alpha)==0 and max(alpha)<=math.ceil(c['opacity']*255), (mode,min(alpha),max(alpha))
    if mode == 'spectrum':
        assert max(alpha) >= 240
    print(mode,'alpha',max(alpha),'lit pixels',sum(v>0 for v in alpha))
    if '--icons' in sys.argv or '--icon='+mode in sys.argv:
        icon(data,mode)
e.weights=[float(m=='ambient') for m in MODES]
for volume in (0.,.03,.35):
    e.energy=e.bass=volume
    alpha=render()[3::4]
    assert max(alpha[:384])==0
    if volume==0.:
        assert 50 < max(alpha) < 130
    elif volume==.03:
        assert max(alpha)>150
    else:
        assert sum(alpha[95*384:96*384])/384 > 60
print('Ambient idle glow, quiet response and spread passed')
e.weights=[1.]+[0.]*9
for edge in ('top','bottom','left','right'):
    w,h=(384,144) if edge in ('top','bottom') else (144,384)
    a=render(edge,w,h)[3::4]
    first,last=(a[:w],a[-w:]) if w>h else (a[::w],a[w-1::w])
    if edge in ('top','right'):
        first,last=last,first
    assert sum(first)>sum(last)*5,edge
e.reveal=0
assert max(render()[3::4])==0
gpu.close()
print('All four origins and full retraction passed')
