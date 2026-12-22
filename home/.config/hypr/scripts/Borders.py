#!/usr/bin/env python3
"""Glass Hypr border and tiled window settings. No background process."""
import argparse
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

STATE = Path.home()/'.local/state/glass-hypr/borders'
THEME = Path(__file__).resolve().parents[1]/'hyde-lua/borders.rasi'
MODES = {
    'orbit':   ('Orbit', 'Rotate a smooth gradient'),
    'cycle':   ('Color cycle', 'Fade through three colors'),
    'corner':  ('Corner loader', 'Sweep a bright corner'),
    'twin':    ('Twin lights', 'Two opposing highlights'),
    'vibrate': ('Vibrate', 'Reverse and twist the stripes'),
    'comet':   ('Comet', 'Move a soft trail across the edges'),
    'prism':   ('Prism', 'Rotate mirrored bands'),
    'breathe': ('Breathe', 'Fade the gradient in and out'),
    'still':   ('Still', 'Fixed gradient'),
    'solid':   ('Solid', 'Use the first color only'),
}
PALETTES = {
    'Glass':     '89dceb b4befe cba6f7',
    'Lagoon':    '2de2e6 458bff 2255ed',
    'Aurora':    '57f5ad 54ccff b58cff',
    'Matcha':    'ddf6ad 98d79a 50bda0',
    'Sunset':    'ffcd80 ff7789 c678ff',
    'Ember':     'ffe297 ff944d eb435b',
    'Sakura':    'ffd4e6 ff8bc8 ca93ff',
    'Electric':  '3de4ff 8055ff ff55d8',
    'Moonlight': 'f6f7ff bac6e5 8492b6',
}
SPEEDS = ['slow','normal','quick']
GAPS = ['6','10','14','18']
WIDTHS = ['1','2','3','4','5']
# Preset order matches the fields read by borders.lua.
DEFAULT = ['prism','normal','3','10',*PALETTES['Glass'].split(),'545d78']


def valid(s):
    return (len(s) == 8 and s[0] in MODES and s[1] in SPEEDS and
            s[2] in WIDTHS and s[3] in GAPS and
            all(re.fullmatch('[0-9a-f]{6}', v) for v in s[4:]))


def load():
    if STATE.is_symlink():
        raise ValueError('Refusing to replace a linked settings file')
    if STATE.is_file():
        with STATE.open(encoding='ascii', errors='replace') as f:
            s = f.read(128).split()
        if valid(s):
            return s
    return DEFAULT.copy()


def save(s):
    if not valid(s):
        raise ValueError('Invalid border settings')
    STATE.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STATE.parent) as folder:
        tmp = Path(folder)/'settings'
        tmp.write_text(' '.join(s)+'\n')
        tmp.replace(STATE)


def palette(s):
    return next((name for name, colors in PALETTES.items()
                 if colors.split() == s[4:7]), 'Custom')


def sample(colors):
    return ''.join(f'<span foreground="#{h}">●</span>' for h in colors)


def rofi(title, message, rows=None, current=0):
    cmd = ['rofi','-no-config','-theme',str(THEME),'-dmenu','-i','-p',title,'-mesg',message]
    if rows is not None:
        cmd += ['-markup-rows','-no-custom','-format','i','-selected-row',str(current)]
    proc = sp.run(cmd, input='\n'.join(rows or []), text=True, stdout=sp.PIPE)
    if proc.returncode == 1:
        return None
    proc.check_returncode()
    value = proc.stdout.strip()
    return int(value) if rows is not None else value


def choose(title, message, options, current=-1):
    rows = [('✓  ' if i == current else '   ')+text for i,text in enumerate(options)]
    return rofi(title, message, rows, max(0,current))


def custom(count):
    example = '#89dceb #b4befe #cba6f7' if count == 3 else '#545d78'
    values = rofi('Hex colors', 'Example   '+example)
    if values is None:
        return None
    values = [v.removeprefix('#').lower() for v in values.replace(',', ' ').split()]
    if len(values) not in (1,count) or not all(re.fullmatch('[0-9a-f]{6}', v) for v in values):
        raise ValueError('Use six-digit hex colors like '+example)
    return values*count if len(values)==1 else values


def menu(s):
    while True:
        idx = choose('Borders', 'Glass Hypr    /    Enter to apply    ·    Esc to close', [
            f'Motion          {MODES[s[0]][0]}',
            f'Active colors   {sample(s[4:7])}  {palette(s)}',
            f'Inactive color  {sample(s[7:])}  #{s[7]}',
            f'Speed           {s[1].title()}',
            f'Border width    {s[2]} px',
            f'Tile spacing    {s[3]} px',
            'Reset to Glass defaults'])
        if idx is None:
            return None
        if idx == 6:
            return DEFAULT.copy()
        if idx == 0:
            i = choose('Motion', 'Still and Solid stop continuous motion', [
                f'{name:15} {desc}' for name,desc in MODES.values()], list(MODES).index(s[0]))
            if i is None:
                continue
            s[0] = list(MODES)[i]
        elif idx == 1:
            options = [sample(colors.split())+'   '+name for name,colors in PALETTES.items()]
            i = choose('Active colors', 'Solid uses the first swatch', options+['Custom hex colors…'],
                       [*PALETTES,'Custom'].index(palette(s)))
            if i is None:
                continue
            colors = custom(3) if i == len(PALETTES) else list(PALETTES.values())[i].split()
            if not colors:
                continue
            s[4:7] = colors
        elif idx == 2:
            colors = custom(1)
            if not colors:
                continue
            s[7] = colors[0]
        else:
            key = idx-2
            options = [SPEEDS,WIDTHS,GAPS][key-1]
            labels = [v.title() if key==1 else v+' px' for v in options]
            i = choose(['Speed','Border width','Tile spacing'][key-1],
                       ['Motion rate','Thickness around each window','Between tiles and along the screen edge'][key-1],
                       labels, options.index(s[key]))
            if i is None:
                continue
            s[key] = options[i]
        return s


def notify(text):
    print(text)
    try:
        sp.run(['notify-send','-a','Glass Hypr','-t','2200','Window borders',text],check=False)
    except FileNotFoundError:
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',nargs='?',default='menu',choices=['menu','next','show','reset',*MODES])
    action = parser.parse_args().action
    old = load()
    if action == 'show':
        print(' '.join(old))
        return
    if not os.getenv('HYPRLAND_INSTANCE_SIGNATURE'):
        raise ValueError('Run inside Hyprland')
    s = old.copy()
    if action == 'menu':
        s = menu(s)
        if s is None:
            return
    elif action == 'next':
        s[0] = list(MODES)[(list(MODES).index(s[0])+1)%len(MODES)]
    elif action == 'reset':
        s = DEFAULT.copy()
    else:
        s[0] = action
    if s != old:
        save(s)
    try:
        result = sp.run(['hyprctl','eval','glass_borders.apply()'],capture_output=True,text=True,check=True)
        if result.stdout.strip().lower() not in ('','ok','nil','true'):
            raise ValueError(result.stdout.strip()[:160])
    except (OSError,sp.SubprocessError,ValueError):
        if s != old:
            save(old)
        raise ValueError('Could not apply borders. Reload Hyprland and try again.')
    notify(f'{MODES[s[0]][0]}  ·  {palette(s)}  ·  {s[1]}  ·  {s[2]} px border  ·  {s[3]} px gaps')


if __name__ == '__main__':
    try:
        main()
    except (OSError,ValueError,sp.SubprocessError) as error:
        notify(str(error))
        sys.exit(1)
