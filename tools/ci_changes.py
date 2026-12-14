#!/usr/bin/env python3
"""Select CI surfaces from the complete Git diff, without API file-list limits."""
import argparse
import os
from pathlib import PurePosixPath
import subprocess


def classify(paths):
    checks = dict.fromkeys(('lua', 'python', 'package', 'workflows'), False)
    for path in paths:
        if path in {'.github/workflows/ci.yml', 'tools/ci_changes.py'}:
            return dict.fromkeys(checks, True)
        if path.endswith('.lua') or path in {
            '.luacheckrc', '.stylua.toml', '.github/workflows/lua.yml'
        }:
            checks['lua'] = True
        # Locale parity is a Python check. A translation-only edit must still fail
        # when a section, key or __N__ placeholder drifts from English.
        if path.startswith('locale/') and path.endswith('.cfg'):
            checks['python'] = True
        if path.endswith('.py') or path in {
            '.ruff.toml', '.github/workflows/python.yml',
            # These two sentences quote assert len(tips)==N. A docs-only edit
            # must still run the regression that keeps that count identical.
            'docs/guides/progression.md', 'docs/contributing/validation.md',
            # The engine log is an archived snapshot. A docs-only edit must still
            # fail if a page calls that file the current run.
            'docs/test-results.txt', 'docs/README.md',
            # Graphics walks share prototypes/sprite_layer.lua. Editing a caller
            # must still run the regression that rejects the #41 width-or-size filter.
            'prototypes/sprite_layer.lua', 'prototypes/production.lua',
            'prototypes/enemies.lua', 'prototypes/stomp-a-trons.lua',
        }:
            checks['python'] = True
        if path in {
            '.github/release-please-config.json', '.github/release-please-manifest.json',
            '.github/version.txt', '.github/workflows/release.yml',
            '.github/workflows/publish.yml',
        }:
            checks['python'] = checks['package'] = True
        if path.startswith('.github/workflows/'):
            checks['workflows'] = True
        parts = PurePosixPath(path).parts
        shipped = parts[0] not in {'tests', 'tools', 'docs', 'AGENTS.md', 'CONTRIBUTING.md'} and not any(
            part.startswith('.') or part in {'build', '__pycache__'} for part in parts
        )
        if shipped or path in {
            'tools/package.py', 'tools/validate_package.py', '.github/workflows/package.yml'
        }:
            checks['package'] = True
    return checks


def changed_paths(base, head='HEAD'):
    # Disabling rename detection includes both the old and new surfaces. NUL
    # separators preserve filenames with whitespace/newlines. Git errors fail CI.
    result = subprocess.check_output([
        'git', 'diff', '--no-renames', '--name-only', '-z', base, head, '--'
    ])
    return [os.fsdecode(path) for path in result.split(b'\0') if path]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True)
    args = parser.parse_args()
    for check, enabled in classify(changed_paths(args.base)).items():
        print(f'{check}={str(enabled).lower()}')
