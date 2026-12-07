#!/usr/bin/env python3
"""Assemble per-PR player notes for development packages and stable releases."""
import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import subprocess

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


def render(history, version, notes, *, development=True, day=None):
    header = SEPARATOR + f'Version: {version}\n'
    if day is not None:
        header += f'Date: {day}\n'
    if development:
        header += '  Info:\n    - Development snapshot.\n'
    elif not notes:
        notes = '  Info:\n    - No player-facing changes.\n'
    return header + notes + history


def preparation_date(text, version):
    """The date already written for this version, if finalization ran before."""
    header = SEPARATOR + f'Version: {version}\n'
    if not text.startswith(header):
        return None
    section = text[len(header):].split(SEPARATOR, 1)[0]
    for line in section.splitlines():
        if line.startswith('Date: '):
            return date.fromisoformat(line.removeprefix('Date: ')).isoformat()
    return None


def with_merge_date(history, commit=None):
    """Date the latest undated section from the release PR that produced it."""
    version_line, body = history.removeprefix(SEPARATOR).split('\n', 1)
    if body.startswith('Date: '):
        return history
    version = version_line.removeprefix('Version: ')
    repo = os.environ['GITHUB_REPOSITORY']
    if commit is None:
        commit = subprocess.check_output([
            'gh', 'api', f'repos/{repo}/commits/refs/tags/v{version}', '--jq', '.sha',
        ], text=True).strip()
    merged = subprocess.check_output([
        'gh', 'api', f'repos/{repo}/commits/{commit}/pulls', '--paginate', '--jq',
        '.[] | select(.base.ref == "main" and .head.ref == "release-please--branches--main"'
        ' and .head.repo.full_name == .base.repo.full_name and .merged_at != null)'
        ' | [.merge_commit_sha, .merged_at] | @tsv',
    ], text=True)
    dates = [row.split('\t', 1)[1] for row in merged.splitlines() if row.startswith(commit + '\t')]
    if len(dates) != 1:
        raise ValueError(f'Could not identify the merged release PR for v{version} ({commit})')
    day = date.fromisoformat(dates[0][:10]).isoformat()
    return SEPARATOR + version_line + f'\nDate: {day}\n' + body


def finalize(root, notes_from=None, day=None):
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
    # A workflow refresh (--notes-from) keeps the date already on this version.
    if notes_from is not None:
        day = preparation_date(current, version) or day
    if day is None:
        raise ValueError('Pass --date YYYY-MM-DD when preparing a player changelog section')
    day = date.fromisoformat(day).isoformat()
    history = current if notes_from is None else released_history(notes_from)
    notes = collect_notes(pending if notes_from is None else note_files(notes_from))
    result = render(with_merge_date(history), version, notes, development=False, day=day)
    validate_changelog(result, version)
    path.write_text(result, encoding='utf-8')
    for fragment in pending:
        fragment.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--notes-from', type=Path, help='Trusted main checkout snapshot with history and note files')
    mode.add_argument('--stamp-merge-date', type=Path, metavar='CHANGELOG',
                      help='Fill the latest undated section from the tagged release PR merge')
    parser.add_argument('--date', help='UTC day the release workflow first prepares this section, YYYY-MM-DD')
    args = parser.parse_args()
    if args.stamp_merge_date is None:
        finalize(ROOT, args.notes_from, args.date)
    else:
        history = args.stamp_merge_date.read_text(encoding='utf-8')
        commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
        dated = with_merge_date(history, commit)
        if dated != history:
            args.stamp_merge_date.write_text(dated, encoding='utf-8')
