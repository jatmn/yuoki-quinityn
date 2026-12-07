#!/usr/bin/env python3
"""Assemble Factorio release notes and stamp the pending release date.

Player-facing notes for the next release live in changelog/unreleased/*.txt, one
file per change, so ordinary pull requests do not edit changelog.txt. The release
workflow folds those files into changelog.txt and then removes them.

Each refresh stamps the same calendar day on the newest changelog section and on
info.json's top-level "date". The day is today in America/Los_Angeles. A later
refresh overwrites that pending day. Older sections are copied through unchanged,
and the published zip uses the committed files with no second date at merge time.

Copy this file into another mod as-is. Override paths or the timezone with
tools/release-metadata.json, or pass --config. Keys: timezone, info, changelog,
notes, version_file, manifest. Values are paths inside the repository.

Quinityn assembles the note text with tools/release_notes.py, which is what
development packages already use. The stamp, the clock, and this command line
match the jatz-distribution release tool.
"""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from release_notes import collect_notes, note_files, released_history, render, SEPARATOR

ROOT = Path(__file__).resolve().parents[1]
# Release Please's simple manifest layout. A copied repo can replace these.
DEFAULT_CONFIG = {
    'timezone': 'America/Los_Angeles',
    'info': 'info.json',
    'changelog': 'changelog.txt',
    'notes': 'changelog/unreleased',
    'version_file': '.github/version.txt',
    'manifest': '.github/release-please-manifest.json',
}


def load_layout(path=None):
    """Default paths, plus tools/release-metadata.json or an explicit config file."""
    layout = dict(DEFAULT_CONFIG)
    if path is None:
        bundled = Path(__file__).resolve().parent / 'release-metadata.json'
        path = bundled if bundled.is_file() else None
    if path is not None:
        overrides = json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(overrides, dict):
            raise ValueError('Release metadata config must be a JSON object')
        unknown = sorted(set(overrides) - set(DEFAULT_CONFIG))
        if unknown:
            raise ValueError('Unknown release metadata setting: ' + ', '.join(unknown))
        layout.update(overrides)
    for key in ('info', 'changelog', 'notes', 'version_file', 'manifest'):
        value = layout[key]
        if not isinstance(value, str) or not value or Path(value).is_absolute() or '..' in Path(value).parts:
            raise ValueError(f'Release metadata path must stay inside the repository: {key}')
    if not isinstance(layout['timezone'], str) or not layout['timezone']:
        raise ValueError('Release metadata timezone must be a zone name')
    ZoneInfo(layout['timezone'])
    return layout


LAYOUT = load_layout()


def pacific_today(now=None, zone=None):
    """YYYY-MM-DD for an aware instant. The default zone is America/Los_Angeles."""
    if now is None:
        now = datetime.now(timezone.utc)
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError('Clock instant must be timezone-aware')
    return now.astimezone(ZoneInfo(zone or LAYOUT['timezone'])).date().isoformat()


def read_version(root, layout):
    info = json.loads((root / layout['info']).read_text(encoding='utf-8'))
    version = info['version']
    manifest = json.loads((root / layout['manifest']).read_text(encoding='utf-8'))
    recorded = (root / layout['version_file']).read_text(encoding='utf-8').strip()
    if manifest.get('.') != version or recorded != version:
        raise ValueError('Release version records must match info.json')
    return info, version


def iso_day(value):
    """YYYY-MM-DD, or None for another Factorio date form such as 06. 12. 2026."""
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        return None


def write_info_date(root, day, layout):
    """Set info.json's top-level date, keeping every other field. The key sits after version."""
    path = root / layout['info']
    info = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(info, dict):
        raise ValueError('info.json must be a JSON object')
    ordered = {}
    for key, value in info.items():
        if key == 'date':
            continue
        ordered[key] = value
        if key == 'version':
            ordered['date'] = day
    if 'date' not in ordered:
        ordered['date'] = day
    rendered = json.dumps(ordered, indent=2, ensure_ascii=False) + '\n'
    if path.read_text(encoding='utf-8') != rendered:
        path.write_text(rendered, encoding='utf-8')


def finalize(root, day=None, source=None, now=None, layout=None):
    """Write the pending section. `day` wins; otherwise `now` (or the current instant) supplies the Pacific day."""
    from validate_package import validate_changelog

    root = Path(root)
    layout = layout or LAYOUT
    day = pacific_today(now, layout['timezone']) if day is None else date.fromisoformat(day).isoformat()
    version = read_version(root, layout)[1]
    path = root / layout['changelog']
    current = released_history(root, layout['changelog'])
    pending = note_files(root, layout['notes'])
    header = SEPARATOR + f'Version: {version}\n'
    if source is None and not pending and current.startswith(header):
        validate_changelog(current, version)
        # A retry after a failed info.json write copies the prepared section's day. It does not pick a new one.
        section = current[len(header):].split(SEPARATOR)[0]
        stamped = next((line[6:] for line in section.splitlines() if line.startswith('Date: ')), None)
        recovered = iso_day(stamped) if stamped else None
        if recovered:
            write_info_date(root, recovered, layout)
        return
    if source is None:
        history, notes = current, collect_notes(pending)
    else:
        source = Path(source)
        history = released_history(source, layout['changelog'])
        notes = collect_notes(note_files(source, layout['notes']))
    # `history` is every older section. Only this newest section gets `day`.
    result = render(history, version, notes, development=False)
    result = header + f'Date: {day}\n' + result[len(header):]
    validate_changelog(result, version)
    path.write_text(result, encoding='utf-8')
    write_info_date(root, day, layout)
    for fragment in pending:
        fragment.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='Mod repository root')
    parser.add_argument('--date', help='Release day YYYY-MM-DD. Default: today in America/Los_Angeles')
    parser.add_argument('--now', help='Timezone-aware ISO-8601 instant used when --date is omitted')
    parser.add_argument('--notes-from', type=Path,
                        help='Directory with the trusted changelog and unreleased note files')
    parser.add_argument('--config', type=Path, help='JSON overrides for paths and timezone')
    args = parser.parse_args()
    layout = load_layout(args.config) if args.config is not None else LAYOUT
    instant = None
    if args.now is not None:
        instant = datetime.fromisoformat(args.now.replace('Z', '+00:00'))
        if instant.tzinfo is None or instant.utcoffset() is None:
            raise SystemExit('--now must include a timezone offset')
    finalize(args.root, args.date, args.notes_from, now=instant, layout=layout)
