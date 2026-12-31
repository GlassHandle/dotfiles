"""Exercise the installer and config without starting any desktop services."""
import os
from pathlib import Path
import subprocess
import tempfile
import gi

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk

repo = Path(__file__).resolve().parents[1]
install = repo / 'install.sh'


def run(*cmd, success=True):
    result = subprocess.run(cmd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    if (result.returncode == 0) != success:
        raise RuntimeError(result.stdout[-2000:])
    return result.stdout


with tempfile.TemporaryDirectory(prefix='glass-test-') as tmp:
    root = Path(tmp)
    home = root/'another-user'
    home.mkdir()
    env = dict(HOME=str(home), XDG_CONFIG_HOME=str(home/'.config'),
               XDG_RUNTIME_DIR=tmp, XDG_DATA_HOME=str(home/'.local/share'),
               XDG_STATE_HOME=str(home/'.local/state'), XDG_CACHE_HOME=str(home/'.cache'),
               PATH='/usr/bin:/bin', LANG='C.UTF-8')
    run(install, '--dry-run')
    assert not list(home.iterdir())
    pictures = home/'Pictures'
    pictures.symlink_to(root)
    assert 'Add Pictures/' not in run(install, '--dry-run')
    pictures.unlink()
    hypr = home/'.config/hypr'
    hypr.mkdir(parents=True)
    entry = hypr/'hyprland.lua'
    entry.write_text('-- old')
    other = hypr/'keep'
    other.write_text('unrelated')
    default = home/'.config/waybar/config'
    default.parent.mkdir()
    default.symlink_to('../hypr/keep')
    print(run(install).strip())
    backups = home/'.local/state/glass-hypr/backups'
    backup, = backups.iterdir()
    assert run(install).startswith('0 files')
    assert not [p for p in home.rglob('*') if backups not in p.parents and p.is_symlink() and not p.exists()]
    assert default.samefile(hypr/'waybar/config')
    result = run('Hyprland', '--verify-config', '-c', entry)
    assert 'config ok' in result, result[-1500:]
    picker = hypr/'hyde-lua/hyde-picker'
    print(run(picker, 'check').splitlines()[-1])
    walls = pictures/'wallpapers/Glass-Hypr'
    expected = {home/p.relative_to(repo/'home') for p in (repo/'home/Pictures/wallpapers').glob('*/*.png')}
    assert len(list((walls.parent/'Anime').glob('*.png'))) == 8
    found = run('python3', '-B', '-c', """
import runpy, sys
for path in runpy.run_path(sys.argv[1])['wallpapers']('Graphite Mono')[1]:
    print(path)
""", picker)
    assert expected and set(map(Path, found.splitlines())) == expected
    for script in (hypr/'scripts').glob('*.sh'):
        run('bash', '-n', script)
    bar = hypr/'waybar'
    Gtk.CssProvider().load_from_path(str(default.with_name('style.css')))
    style = bar/'style.css'
    original = style.readlink()
    styles = list((bar/'style').glob('*.css'))
    for path in styles:
        style.unlink()
        style.symlink_to(path)
        Gtk.CssProvider().load_from_path(str(bar/'active.css'))
    style.unlink()
    style.symlink_to(original)
    print(f'Lua config, bar scripts and {len(styles)} styles passed')
    undo = (install, '--restore', backup.name)
    run(*undo, '--dry-run')
    assert entry.read_text() != '-- old'
    run(*undo)
    assert entry.read_text() == '-- old' and other.read_text() == 'unrelated'
    assert default.readlink() == Path('../hypr/keep')
    assert not (bar/'active.css').exists()
    assert not any(path.exists() for path in expected)
    personal = walls/'ember-ridge.png'
    personal.write_bytes(b'personal wallpaper')
    run(install)
    assert personal.read_bytes() == b'personal wallpaper'
    backup2, = set(backups.iterdir()) - {backup}
    entry.write_text('-- later edit')
    assert 'Kept later edit' in run(install, '--restore', backup2.name, success=False)
    assert entry.read_text() == '-- later edit'
    assert personal.read_bytes() == b'personal wallpaper'
    run(install, '--restore', '..', success=False)
    print('Dry run, reinstall, rollback and later edits passed')
