"""Minimal GL 3.3 bindings for the host's current Gtk.GLArea context."""
from ctypes import (CDLL, c_uint as U, c_int as I, c_float as F, c_void_p as P,
                    c_char_p as S, c_ubyte as Byte, byref, create_string_buffer)
from common import BINS,ROOT

lib = CDLL('libGL.so.1')
def bind(name,result,*args):
    func = getattr(lib,'gl'+name)
    func.argtypes,func.restype = args,result
    globals()[name] = func

bind('CreateProgram',U)
bind('CreateShader',U,U)
bind('ShaderSource',None,U,I,P,P)
bind('CompileShader',None,U)
bind('GetShaderiv',None,U,U,P)
bind('GetProgramiv',None,U,U,P)
bind('GetShaderInfoLog',None,U,I,P,P)
bind('GetProgramInfoLog',None,U,I,P,P)
bind('AttachShader',None,U,U)
bind('DeleteShader',None,U)
bind('LinkProgram',None,U)
bind('UseProgram',None,U)
bind('DeleteProgram',None,U)
bind('GenVertexArrays',None,I,P)
bind('BindVertexArray',None,U)
bind('DeleteVertexArrays',None,I,P)
bind('GenTextures',None,I,P)
bind('DeleteTextures',None,I,P)
bind('ActiveTexture',None,U)
bind('BindTexture',None,U,U)
bind('TexParameteri',None,U,U,I)
bind('TexImage2D',None,U,I,I,I,I,I,U,U,P)
bind('TexSubImage2D',None,U,I,I,I,I,I,U,U,P)
bind('GetUniformLocation',I,U,S)
bind('Uniform1i',None,I,I)
bind('Uniform1f',None,I,F)
bind('Uniform1fv',None,I,I,P)
bind('Uniform2f',None,I,F,F)
bind('Uniform3f',None,I,F,F,F)
bind('Viewport',None,I,I,I,I)
bind('Disable',None,U)
bind('DrawArrays',None,U,I,I)
bind('GetError',U)
bind('GetString',S,U)
TEXTURE,RED,UNSIGNED_BYTE = 0x0de1,0x1903,0x1401


def check(obj, shader):
    ok = I()
    (GetShaderiv if shader else GetProgramiv)(obj,0x8b81 if shader else 0x8b82,byref(ok))
    if not ok.value:
        log = create_string_buffer(8192)
        (GetShaderInfoLog if shader else GetProgramInfoLog)(obj,len(log),None,log)
        raise RuntimeError(log.value.decode(errors='replace'))


class Renderer:
    def __init__(self):
        self.program = CreateProgram()
        for filename,kind in [('fullscreen.vert',0x8b31), ('modes.frag',0x8b30)]:
            shader = CreateShader(kind)
            src = S((ROOT/filename).read_bytes())
            ShaderSource(shader,1,byref(src),None)
            CompileShader(shader)
            check(shader,True)
            AttachShader(self.program,shader)
            DeleteShader(shader)
        LinkProgram(self.program)
        check(self.program,False)
        self.loc = {}
        self.vao,self.tex = U(),U()
        GenVertexArrays(1,byref(self.vao))
        GenTextures(1,byref(self.tex))
        ActiveTexture(0x84c0)
        BindTexture(TEXTURE,self.tex)
        for param,value in ((0x2800,0x2601),(0x2801,0x2601),(0x2802,0x812f),(0x2803,0x2901)):
            TexParameteri(TEXTURE,param,value)
        TexImage2D(TEXTURE,0,0x8229,BINS,256,0,RED,UNSIGNED_BYTE,None)
        BindTexture(TEXTURE,0)

    def uniform(self,key):
        if key not in self.loc:
            self.loc[key] = GetUniformLocation(self.program,key.encode())
        return self.loc[key]

    def draw(self,rect,scale,e,c,colors):
        u = self.uniform
        edge = ('top','bottom','left','right').index(rect.edge)
        Viewport(0,0,rect.w*scale,rect.h*scale)
        for flag in (0x0be2,0x0c11,0x0b71,0x0b44):
            Disable(flag)
        UseProgram(self.program)
        BindVertexArray(self.vao)
        ActiveTexture(0x84c0)
        BindTexture(TEXTURE,self.tex)
        data = (Byte*len(e.history)).from_buffer(e.history)
        TexSubImage2D(TEXTURE,0,0,0,BINS,256,RED,UNSIGNED_BYTE,data)
        Uniform1i(u('history'),0)
        Uniform1i(u('edge'),edge)
        Uniform2f(u('size'),*((rect.w,rect.h) if edge<2 else (rect.h,rect.w)))
        for i,color in enumerate(colors):
            Uniform3f(u('c'+str(i)),*color)
        Uniform1fv(u('weight[0]'),10,(F*10)(*e.weights))
        for k,v in dict(clockTime=e.age,rainTime=e.rain_time,energy=e.energy,
                        bass=e.bass,beatAge=e.beat_age,head=e.head,reveal=e.expansion,
                        opacity=c['opacity'],bars=c['bars'],spacing=c['spacing'],
                        gravity=c['gravity'],particleDecay=c['particle_decay'],fps=c['fps']).items():
            Uniform1f(u(k),v)
        DrawArrays(4,0,3)
        BindVertexArray(0)
        BindTexture(TEXTURE,0)
        UseProgram(0)

    def close(self):
        DeleteTextures(1,byref(self.tex))
        DeleteVertexArrays(1,byref(self.vao))
        DeleteProgram(self.program)
