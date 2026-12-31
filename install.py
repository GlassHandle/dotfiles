"""Install the selected Glass Hypr files in the invoking user's home."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'home'
HOME = Path.home().resolve()
BACKUPS = HOME / '.local/state/glass-hypr/backups'
WALLPAPER_DIRS = {Path('Pictures/wallpapers/Glass-Hypr'), Path('Pictures/wallpapers/Anime')}


def die(reason):
    raise SystemExit(reason)


def target(name, *, planning=False):
    rel = Path(name)
    wallpaper = rel.parent in WALLPAPER_DIRS and rel.suffix == '.png'
    if not rel.parts or rel.is_absolute() or '..' in rel.parts or (
            rel.parts[0] not in {'.config', '.local'} and not wallpaper):
        die(f'Invalid install path {name}')
    parent = HOME
    for part in rel.parts[:-1]:
        parent = parent / part
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            if planning and wallpaper:
                print('Skipping wallpaper under', parent)
                return None
            die(f'Cannot safely merge through {parent}. No directory was replaced.')
    dest = HOME / rel
    if planning and wallpaper and (dest.is_symlink() or dest.exists()):
        return None
    return dest


def stamp(p):
    if p.is_symlink():
        return 'link:' + os.readlink(p)
    if not p.exists():
        return None
    if not p.is_file():
        die(f'Expected a file at {p}')
    return f'{p.stat().st_mode & 0o777:o}:' + hashlib.sha256(p.read_bytes()).hexdigest()


def put(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix='.glass-') as temp:
        staged = Path(temp) / 'file'
        shutil.copy2(src, staged, follow_symlinks=False)
        staged.replace(dest)


def restore(path, dry=False):
    records = json.loads((path / 'manifest.json').read_text())
    skipped = 0
    for name, old, new in reversed(records):
        dest = target(name)
        current = stamp(dest)
        if current == old:
            continue
        if current != new:
            print('Kept later edit:', name)
            skipped += 1
            continue
        src = path / 'originals' / name
        if old and stamp(src) != old:
            die(f'Backup changed for {name}')
        print('Would restore' if dry else 'Restoring', name)
        if not dry:
            if old:
                put(src, dest)
            else:
                dest.unlink()
    return skipped


def plan():
    if not (SOURCE / '.config/hypr/hyprland.lua').is_file():
        die('Missing configuration tree')
    for src in sorted(SOURCE.rglob('*'), key=lambda p: (p.name == 'hyprland.lua', str(p))):
        if src.is_symlink():
            if os.path.isabs(os.readlink(src)) or not src.resolve(strict=True).is_relative_to(SOURCE):
                die(f'Invalid link {src}')
        elif src.is_dir():
            continue
        rel = src.relative_to(SOURCE)
        name = str(rel)
        if rel.parent in WALLPAPER_DIRS and src.is_symlink():
            die(f'Invalid wallpaper link {src}')
        dest = target(name, planning=True)
        if dest is None:
            continue
        old, new = stamp(dest), stamp(src)
        if old == new:
            continue
        if name == '.local/bin/hyde-shell' and old:
            print('Keeping existing hyde-shell')
            continue
        yield name, old, new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true', help='preview changes without writing')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--restore', metavar='ID', help='undo an installation by backup ID')
    group.add_argument('--packages', action='store_true', help='also install listed Arch packages via pacman')
    args = parser.parse_args()
    if os.geteuid() == 0 or os.environ.get('SUDO_USER'):
        die('Run as the desktop user, without sudo.')
    target('.local/state/glass-hypr/backups/check')
    if args.restore is not None:
        if args.restore in {'', '.', '..'} or Path(args.restore).name != args.restore:
            die('Invalid backup ID')
        path = BACKUPS / args.restore
        if path.parent != BACKUPS or path.is_symlink() or not (path/'manifest.json').is_file():
            die('Unknown backup ID')
        return int(bool(restore(path, args.dry_run)))
    records = list(plan())
    print(f'{len(records)} files or links would change, {sum(bool(old) for _,old,_ in records)} would be backed up.')
    if args.packages:
        packages = (ROOT/'packages.txt').read_text().split()
        if not shutil.which('pacman'):
            die('Automatic package installation requires Arch Linux and pacman.')
        cmd = ['sudo', 'pacman', '-S', '--needed', *packages]
        print(' '.join(cmd))
        if not args.dry_run:
            subprocess.run(cmd, check=True)
    if args.dry_run:
        for name,old,_ in records:
            print('Replace' if old else 'Add',name)
        return
    if not records:
        return
    BACKUPS.mkdir(parents=True, mode=0o700, exist_ok=True)
    backup = Path(tempfile.mkdtemp(dir=BACKUPS, prefix=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-')))
    for name,old,_ in records:
        if old:
            put(target(name), backup/'originals'/name)
    (backup/'manifest.json').write_text(json.dumps(records, indent=2))
    print(f'Rollback: ./install.sh --restore {backup.name}',flush=True)
    try:
        for name,old,new in records:
            dest = target(name)
            if stamp(dest) != old or stamp(SOURCE/name) != new:
                die(f'File changed during installation: {name}')
            put(SOURCE/name, dest)
    except BaseException:
        restore(backup)
        raise
    print('Installed Glass Hypr. Start a fresh Hyprland session to load the startup programs.')


if __name__ == '__main__':
    sys.exit(main())
