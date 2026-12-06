#!/usr/bin/env python3
"""Assemble per-PR player notes for development packages and stable releases."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SEPARATOR = '-' * 99 + '\n'
NOTES = Path('changelog/unreleased')
CATEGORIES = (
    'Major Features', 'Features', 'Minor Features', 'Graphics', 'Sounds', 'Optimizations',
    'Balancing', 'Combat', 'Circuit Network', 'Changes', 'Bugfixes', 'Modding', 'Scripting',
    'Gui', 'Info',
)


def released_history(root):
    history = (root / 'changelog.txt').read_text(encoding='utf-8')
    if history.startswith(SEPARATOR + 'Version: Unreleased\n'):
        raise ValueError('Move Unreleased notes to changelog/unreleased/<name>.txt')
    return history


def note_files(root):
    directory = root / NOTES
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


def render(history, version, notes, release_date=None):
    header = SEPARATOR + f'Version: {version}\n'
    if release_date is not None:
        header += f'Date: {release_date}\n'
        if not notes:
            notes = '  Info:\n    - No player-facing changes.\n'
    else:
        header += '  Info:\n    - Development snapshot; see its GitHub release for build details.\n'
    return header + notes + history


def preparation_date(changelog, header):
    if not changelog.startswith(header):
        return None
    date_line = changelog[len(header):].split('\n', 1)[0]
    if date_line.startswith('Date: '):
        return date.fromisoformat(date_line[6:]).isoformat()
    return None


def finalize(root, day, notes_from=None, previous_changelog=''):
    # Share the archive's grammar without a module import cycle.
    from validate_package import validate_changelog

    version = json.loads((root / 'info.json').read_text())['version']
    path = root / 'changelog.txt'
    current = released_history(root)
    pending = note_files(root)
    header = SEPARATOR + f'Version: {version}\n'
    if notes_from is None and not pending and current.startswith(header):
        validate_changelog(current, version)
        return
    history = current if notes_from is None else released_history(notes_from)
    notes = collect_notes(pending if notes_from is None else note_files(notes_from))
    prepared_on = (preparation_date(previous_changelog, header)
                   or preparation_date(current, header)
                   or date.fromisoformat(day).isoformat())
    result = render(history, version, notes, release_date=prepared_on)
    validate_changelog(result, version)
    path.write_text(result, encoding='utf-8')
    for fragment in pending:
        fragment.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--date', required=True, help='Release preparation date in UTC (YYYY-MM-DD)')
    parser.add_argument('--notes-from', type=Path, help='Trusted main checkout snapshot with history and note files')
    parser.add_argument('--previous-changelog', type=Path, help='Changelog before Release Please refreshed its PR')
    args = parser.parse_args()
    previous = args.previous_changelog.read_text(encoding='utf-8') if args.previous_changelog else ''
    finalize(ROOT, args.date, args.notes_from, previous)
