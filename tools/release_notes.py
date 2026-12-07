#!/usr/bin/env python3
"""Assemble per-PR player notes for development packages and stable releases."""
from pathlib import Path
import re

SEPARATOR = '-' * 99 + '\n'
NOTES = Path('changelog/unreleased')
CATEGORIES = (
    'Major Features', 'Features', 'Minor Features', 'Graphics', 'Sounds', 'Optimizations',
    'Balancing', 'Combat', 'Circuit Network', 'Changes', 'Bugfixes', 'Modding', 'Scripting',
    'Gui', 'Info',
)


def released_history(root, changelog='changelog.txt'):
    history = (root / changelog).read_text(encoding='utf-8')
    if history.startswith(SEPARATOR + 'Version: Unreleased\n'):
        raise ValueError('Move Unreleased notes to changelog/unreleased/<name>.txt')
    return history


def note_files(root, notes=None):
    directory = root / (NOTES if notes is None else notes)
    if directory.parent.is_symlink() or directory.is_symlink():
        raise ValueError(f'{NOTES} must be a directory of regular files')
    if not directory.exists():
        return []
    if not directory.is_dir():
        raise ValueError(f'{NOTES} must be a directory')
    files = sorted(directory.iterdir())
    for path in files:
        if path.is_symlink() or not path.is_file() or path.suffix != '.txt':
            raise ValueError(f'{path}: expected a regular .txt file in {NOTES}')
    return files


def collect_notes(files):
    grouped = {}
    for path in files:
        text = path.read_text(encoding='utf-8')
        if not text.endswith('\n'):
            raise ValueError(f'{path}: expected a note ending with a newline')
        category, has_entry = None, False
        for number, line in enumerate(text.splitlines(), 1):
            if '\t' in line or line != line.rstrip():
                raise ValueError(f'{path}:{number}: tabs or trailing whitespace')
            if not line:
                continue
            if re.fullmatch(r'  \S.*:', line):
                if category is not None and not has_entry:
                    raise ValueError(f'{path}:{number}: category {category} needs an entry')
                category, has_entry = line[2:-1], False
            elif category and (line.startswith('    - ') or (has_entry and line.startswith('      '))):
                grouped.setdefault(category, []).append(line)
                has_entry = True
            else:
                raise ValueError(f'{path}:{number}: expected a category or player note entry')
        if not has_entry:
            raise ValueError(f'{path}: expected an entry in the final category')
    order = [name for name in CATEGORIES if name in grouped] + sorted(grouped.keys() - set(CATEGORIES))
    return ''.join(f'  {name}:\n' + '\n'.join(grouped[name]) + '\n' for name in order)


def next_patch(version):
    major, minor, patch = map(int, version.split('.'))
    if patch >= 65535:
        raise ValueError('Upcoming patch would exceed Factorio version limits')
    return f'{major}.{minor}.{patch + 1}'


def render(history, version, notes, *, development=True):
    header = SEPARATOR + f'Version: {version}\n'
    if development:
        header += '  Info:\n    - Development snapshot.\n'
    elif not notes:
        notes = '  Info:\n    - No player-facing changes.\n'
    return header + notes + history
