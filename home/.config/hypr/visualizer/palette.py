"""Use current Wallust swatches or render just those swatches in private tmpfs."""
import colorsys
import os
import re
import json
import subprocess
import tempfile
import tomllib
from pathlib import Path
from common import RUN

HOME = Path.home()
CSS = HOME/'.config/hypr/waybar/wallust/colors-waybar.css'
LINK = HOME/'.cache/hyde/wall.set'
CONF = HOME/'.config/wallust/wallust.toml'
BASE = ['#89dceb','#b4befe','#cba6f7']


def mtime(p):
    try:
        return p.stat().st_mtime_ns
    except OSError:
        return 0


def source(name):
    wall = LINK.resolve()
    stamp = LINK.lstat().st_mtime_ns if LINK.is_symlink() else mtime(LINK)
    for entry in (HOME/'.cache/awww').glob('*/'+name):
        when = mtime(entry)
        if when < stamp or not entry.is_file() or entry.stat().st_size>16384:
            continue
        raw = entry.read_bytes().rstrip(b'\0').split(b'\0')[-1]
        if raw.startswith(b'/'):
            actual = Path(os.fsdecode(raw))
            if actual.is_file():
                wall, stamp = actual,when
    return (wall, max(stamp,mtime(wall)), mtime(CSS), mtime(CONF))


def swatches():
    if CSS.is_file():
        values = dict(re.findall(r'@define-color\s+color(\d+)\s+(#[0-9a-fA-F]{6})\s*;',CSS.read_text()))
        if all(k in values for k in ('9','12','13')):
            return [values[k] for k in ('9','12','13')]
    return BASE


def derive(key):
    wall,stamp,css,_ = key
    fallback = swatches()
    if not wall.is_file() or (css and css>=stamp):
        return fallback
    with tempfile.TemporaryDirectory(prefix='palette-',dir=RUN) as d:
        config = {'backend':'resized','color_space':'labmixed','palette':'dark16'}
        if CONF.is_file():
            try:
                original = tomllib.loads(CONF.read_text())
                for k in ['backend','color_space','palette','threshold']:
                    if k in original and type(original[k]) in (str,int):
                        config[k] = original[k]
            except ValueError:
                pass
        folder = Path(d)
        (folder/'templates').mkdir()
        (folder/'templates/swatches').write_text('{{color9}} {{color12}} {{color13}}')
        target = folder/'out'
        (folder/'wallust.toml').write_text(''.join(k+'='+json.dumps(v)+'\n' for k,v in config.items())+
            '[templates]\nviz.template="swatches"\nviz.target='+json.dumps(str(target))+'\n')
        try:
            subprocess.run(['wallust','run','--quiet','--skip-sequences','--no-cache','--config-dir',d,str(wall)],
                           env=dict(os.environ,XDG_CACHE_HOME=d),stdout=subprocess.DEVNULL,check=True,timeout=16)
            colors = target.read_text().split()
            if len(colors)==3 and all(re.fullmatch('#[a-fA-F0-9]{6}',v) for v in colors):
                return colors
        except (OSError,subprocess.SubprocessError):
            pass
    return fallback


def rgb(colors):
    result = [tuple(c/255 for c in bytes.fromhex(v[1:])) for v in colors]
    if len(result)==2:
        result.insert(1,tuple((a+b)*.5 for a,b in zip(*result)))
    return result*3 if len(result)==1 else result


def vivid(color):
    hue, saturation, value = colorsys.rgb_to_hsv(*color)
    # Boost midrange saturation while keeping grays neutral and preserving hue.
    saturation += 0.85 * saturation * (1 - saturation)
    return colorsys.hsv_to_rgb(hue, saturation, 0.80 + 0.20 * value)
