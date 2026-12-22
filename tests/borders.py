"""Exercise the menu and verify each style without touching a running desktop."""
from pathlib import Path
import os
import runpy
import subprocess as sp
import tempfile
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]/'home/.config/hypr'
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, HOME=tmp, XDG_CONFIG_HOME=tmp+'/.config',
               XDG_STATE_HOME=tmp+'/.local/state', XDG_RUNTIME_DIR=tmp)
    hypr = Path(tmp)/'.config/hypr'
    hypr.parent.mkdir()
    hypr.symlink_to(root)
    with patch.dict(os.environ, env):
        api = runpy.run_path(str(hypr/'scripts/Borders.py'))
    default = api['DEFAULT']
    assert default[:4] == ['prism','normal','3','10']
    def menu(*answers):
        it = iter(answers)
        with patch.dict(api['menu'].__globals__, rofi=lambda *args: next(it)):
            return api['menu'](default.copy())

    sp.run(['rofi','-rasi-validate',hypr/'hyde-lua/borders.rasi'],env=env, check=True)
    for i, mode in enumerate(api['MODES']):
        s = menu(0,i)
        assert s[0] == mode
        for speed,width,gap in [('slow','1','6'), ('normal','2','10'), ('quick','5','18')]:
            s[1:4] = [speed,width,gap]
            api['save'](s)
            assert api['load']() == s
            verify = Path(tmp)/'check.lua'
            verify.write_text('dofile(os.getenv("HOME").."/.config/hypr/hyprland.lua")\n'
                              'glass_borders.apply()\n'
                              'assert(hl.get_config("general.border_size") == ' + width + ')\n'
                              f'assert(hl.get_config("general.gaps_in").left == {int(gap)//2})\n'
                              f'assert(hl.get_config("general.gaps_out").top == {gap})\n'
                              'glass_borders.pause()\n')
            p = sp.run(['Hyprland','--verify-config','-c',verify], env=env, text=True,
                       stdout=sp.PIPE, stderr=sp.STDOUT)
            assert p.returncode==0 and 'config ok' in p.stdout, (mode,p.stdout[-800:])
    print('All border modes passed the installed Hyprland parser')
    for i,v in enumerate(api['PALETTES'].values()):
        assert menu(1,i)[4:7] == v.split()
    for i,key in enumerate(['SPEEDS','WIDTHS','GAPS']):
        for j,value in enumerate(api[key]):
            assert menu(3+i,j)[1+i] == value
    assert menu(None) is None and menu(0,None,None) is None
    assert menu(6) == default
    assert menu(1,len(api['PALETTES']),'#72B3ff, #8844ef, ffaabb')[4:7]==['72b3ff','8844ef','ffaabb']
    assert menu(2,'#aabbcc')[7]=='aabbcc'
    try:
        menu(2,'bad')
        raise AssertionError('Invalid color accepted')
    except ValueError:
        pass
    api['STATE'].write_text('invalid')
    assert api['load']()==default
    print('Palettes, custom colors, speeds, widths, gaps, reset and cancellation passed')
