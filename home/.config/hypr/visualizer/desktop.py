"""GTK layer-shell host. All outputs share one capture and one GLib event loop."""
from concurrent.futures import ThreadPoolExecutor
import logging
import json
import os
import signal
import time
import gi
import cairo

gi.require_foreign('cairo')
gi.require_version('Gtk','3.0')
gi.require_version('Gdk','3.0')
gi.require_version('GtkLayerShell','0.1')
from gi.repository import Gdk, Gtk, GLib, GtkLayerShell as Layer
from audio import Capture
from engine import Engine
from opengl import Renderer,GetString
from common import STATE, RUN, SIGNATURE, load, settings, bars, placement, query
import palette


def transparent(widget):
    widget.input_shape_combine_region(cairo.Region())
    window = widget.get_window()
    if window is not None:
        window.set_pass_through(True)


class Surface:
    def __init__(self,monitor,rect,config,colors):
        self.monitor = monitor
        self.rect = rect
        self.c = config
        self.colors = self.target = colors
        self.engine = Engine()
        self.renderer = None
        self.last = self.due = time.monotonic()
        w = self.window = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        w.set_decorated(False)
        w.set_resizable(False)
        w.set_app_paintable(True)
        w.set_accept_focus(False)
        w.set_focus_on_map(False)
        w.set_can_focus(False)
        w.set_visual(w.get_screen().get_rgba_visual())
        w.set_name('glass_visualizer')
        Layer.init_for_window(w)
        Layer.set_namespace(w,'glass-visualizer')
        Layer.set_monitor(w,monitor)
        Layer.set_layer(w,Layer.Layer.BOTTOM)
        Layer.set_keyboard_mode(w,Layer.KeyboardMode.NONE)
        Layer.set_exclusive_zone(w,-1)
        Layer.set_anchor(w,Layer.Edge.LEFT,True)
        Layer.set_anchor(w,Layer.Edge.TOP,True)
        Layer.set_margin(w,Layer.Edge.LEFT,rect.x)
        Layer.set_margin(w,Layer.Edge.TOP,rect.y)
        w.connect('realize',transparent)
        w.connect('map',transparent)
        area = self.area = Gtk.GLArea()
        area.set_required_version(3,3)
        area.set_use_es(False)
        area.set_has_alpha(True)
        area.set_auto_render(False)
        area.set_can_focus(False)
        area.set_size_request(rect.w,rect.h)
        area.connect('realize',self.realize)
        area.connect('unrealize',self.release)
        area.connect('render',self.render)
        w.add(area)
        w.set_default_size(rect.w,rect.h)

    def realize(self,area):
        area.make_current()
        if area.get_error():
            logging.error('OpenGL context: %s', area.get_error())
            return
        logging.info('OpenGL renderer %s',GetString(0x1f01))
        try:
            self.renderer = Renderer()
        except Exception:
            logging.exception('Shader initialization failed')

    def release(self,area):
        if self.renderer:
            area.make_current()
            if not area.get_error():
                self.renderer.close()
            self.renderer = None

    def render(self,area,context):
        if self.renderer:
            self.renderer.draw(self.rect,area.get_scale_factor(),self.engine,self.c,self.colors)
        return True

    def frame(self,now,data):
        if not self.c['visible'] and self.engine.reveal==0:
            return None
        if now >= self.due-.0005:
            dt = now-self.last
            step = 1/self.c['fps']
            if not self.window.get_visible():
                self.window.show_all()
                dt = step
            self.due = now+step if now-self.due>step else self.due+step
            self.last = now
            self.engine.step(data,self.c,dt)
            mix = min(1,dt*5)
            self.colors = [tuple(x+(y-x)*mix for x,y in zip(old,new))
                           for old,new in zip(self.colors,self.target)]
            if self.engine.reveal <= 0:
                self.window.hide()
                return None
            self.area.queue_render()
        return self.due


def inventory():
    return query('monitors'),query('layers')


def monitor_for(display,info):
    def score(m):
        g = m.get_geometry()
        return ((m.get_model()==info['name'])*8+
                ((g.x,g.y)==(info['x'],info['y']))*4+
                (m.get_model()==info.get('model'))*2+
                (m.get_manufacturer()==info.get('make')))
    choices = [display.get_monitor(i) for i in range(display.get_n_monitors())]
    return max(choices,key=score,default=None)


class Desktop:
    def __init__(self,display):
        self.display = display
        self.pool = ThreadPoolExecutor(max_workers=2)
        self.config = load()
        self.capture = Capture(GLib)
        self.stamp = palette.mtime(STATE)
        self.surfaces = {}
        self.frames = None
        self.snapshot = None
        self.cache = {}
        self.stopped = False
        self.scanning = False
        self.failures = 0
        self.last_report = None
        self.last_scan = 0
        self.poll()
        GLib.timeout_add(200,self.poll)

    def poll(self):
        stamp = palette.mtime(STATE)
        if stamp != self.stamp:
            self.stamp = stamp
            try:
                self.config = load()
                if self.snapshot:
                    self.sync()
            except (ValueError,TypeError,OSError) as error:
                logging.error('Invalid settings: %s',error)
        now = time.monotonic()
        if not self.scanning and now-self.last_scan>0.75:
            self.scanning = True
            self.last_scan = now
            self.pool.submit(inventory).add_done_callback(lambda f: GLib.idle_add(self.scanned,f))
        return True

    def scanned(self,future):
        self.scanning = False
        if self.stopped:
            return False
        try:
            self.snapshot = future.result()
            self.failures = 0
            self.sync()
        except (OSError,TypeError,ValueError,KeyError) as error:
            self.failures+=1
            if self.failures in (1,8):
                logging.warning('Waiting for Hyprland output information: %s',error)
        return False

    def gradient(self,name,c):
        if c['colors']!='auto':
            return palette.rgb(c['colors'])
        key = palette.source(name)
        if key not in self.cache:
            if len(self.cache)>16:
                self.cache.clear()
            self.cache[key] = palette.swatches()
            def done(f):
                try:
                    self.cache[key]=f.result()
                except Exception:
                    logging.exception('Wallpaper palette failed')
                return False
            self.pool.submit(palette.derive,key).add_done_callback(lambda f: GLib.idle_add(done,f))
        return [palette.vivid(color) for color in palette.rgb(self.cache[key])]

    def sync(self):
        monitors,layers = self.snapshot
        keep=set()
        for info in monitors:
            name = info['name']
            m = monitor_for(self.display,info)
            if not m or info.get('disabled'):
                continue
            size = m.get_geometry()
            c = settings(self.config,name)
            colors = self.gradient(name,c)
            for b in bars(layers,name):
                rect = placement(b,info,size.width,size.height,c['height'])
                if not rect:
                    continue
                key = name,rect
                if key in keep:
                    continue
                keep.add(key)
                if key not in self.surfaces:
                    logging.info('%s %s',name,rect)
                    self.surfaces[key]=Surface(m,rect,c,colors)
                else:
                    s=self.surfaces[key]
                    s.c,s.target=c,colors
        for key in set(self.surfaces)-keep:
            self.surfaces.pop(key).window.destroy()
        report=dict(engine_pid=os.getpid(),cava_pid=self.capture.process.pid,
                    surfaces=[dict(monitor=name,**vars(rect)) for name,rect in self.surfaces])
        if self.last_report!=report:
            tmp=RUN/'active.tmp'
            tmp.write_text(json.dumps(report))
            tmp.replace(RUN/'active.json')
            self.last_report=report
        if self.frames is None and any(s.c['visible'] for s in self.surfaces.values()):
            self.tick()

    def tick(self):
        now=time.monotonic()
        frame=self.capture.sample(now)
        deadlines=[s.frame(now,frame) for s in self.surfaces.values()]
        due=min((v for v in deadlines if v is not None),default=None)
        self.frames = None if due is None else GLib.timeout_add(max(1,round(1000*(due-time.monotonic()))),self.tick)
        return False

    def stop(self):
        self.stopped = True
        self.pool.shutdown(wait=False,cancel_futures=True)
        self.capture.close()
        for s in self.surfaces.values():
            s.window.destroy()
        Gtk.main_quit()
        return False


def run():
    display=Gdk.Display.get_default()
    if not display or not Layer.is_supported() or not SIGNATURE:
        raise RuntimeError('A Hyprland Wayland session with layer-shell is required')
    style=Gtk.CssProvider()
    style.load_from_data(b'#glass_visualizer, #glass_visualizer * {background: transparent; border: none; box-shadow: none;}')
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),style,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    app=Desktop(display)
    (RUN/"ready").write_text(str(os.getpid()))
    for sig in (signal.SIGTERM,signal.SIGINT):
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,sig,app.stop)
    try:
        Gtk.main()
    finally:
        if not app.stopped:
            app.stop()
