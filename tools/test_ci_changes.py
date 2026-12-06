#!/usr/bin/env python3
"""Regressions for CI routing, Lua selection and the guide-chapter count.

No game or dependency mods are loaded. docs/test-results.txt is a dated run
log, not the live chapter count, so it is not one of the sources below.
"""
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

from ci_changes import classify

ROUTER = Path(__file__).with_name('ci_changes.py').resolve()


# Steps that every listed job must run; each copy must stay identical, env included.
REPEATED_STEPS = {('lua.yml', 'Select Lua files for this event'): 2}

# Player guide and validation record quote the prototype test's chapter count.
GUIDE_CHAPTER_COUNTS = (
    ('tests/prototypes.py', re.compile(r'assert len\(tips\)\s*==\s*(\d+)')),
    ('docs/guides/progression.md', re.compile(r'\*\*(\d+)\s+Tips\s+and\s+Tricks\s+chapters\*\*')),
    ('docs/contributing/validation.md', re.compile(r'(\d+)\s+native\s+guide\s+entries')),
)


def guide_chapter_counts(root):
    """Return the chapter count shared by the prototype test and the two docs."""
    counts = {}
    for path, pattern in GUIDE_CHAPTER_COUNTS:
        found = [int(value) for value in pattern.findall((root / path).read_text())]
        if len(set(found)) != 1:
            raise AssertionError(
                f'{path}: expected one guide-chapter count, found {found}. '
                'Keep assert len(tips)==N, **N Tips and Tricks chapters**, and '
                '"N native guide entries" on the same N.'
            )
        counts[path] = found[0]
    unique = set(counts.values())
    if len(unique) != 1:
        detail = ', '.join(f'{path}={count}' for path, count in counts.items())
        raise AssertionError(
            f'Guide chapter counts diverged ({detail}). Set '
            'docs/guides/progression.md and docs/contributing/validation.md to the '
            'same N as assert len(tips)==N in tests/prototypes.py.'
        )
    return next(iter(unique))


def workflow_block(workflow, name):
    text = (ROUTER.parents[1] / '.github/workflows' / workflow).read_text()
    steps = [re.split(r'\n(?=      - |  \S)', step, maxsplit=1)[0]
             for step in text.split(f'      - name: {name}\n')[1:]]
    copies = REPEATED_STEPS.get((workflow, name), 1)
    if len(steps) != copies or len(set(steps)) != 1:
        raise AssertionError(f'{workflow}: expected {copies} identical {name!r} step(s), '
                             f'found {len(steps)} with {len(set(steps))} distinct definition(s)')
    lines = []
    for line in steps[0].split('        run: |\n', 1)[1].splitlines():
        if line.strip() and not line.startswith('          '):
            break
        lines.append(line)
    return textwrap.dedent('\n'.join(lines))


class RoutingTests(unittest.TestCase):
    def test_dispatcher_does_not_execute_changed_router(self):
        command = workflow_block('ci.yml', 'Route the complete Git diff')
        for has_base_router in (True, False):
            with self.subTest(has_base_router=has_base_router), \
                    tempfile.TemporaryDirectory(prefix='quinityn-dispatch-') as directory:
                root = Path(directory)

                def git(*args):
                    return subprocess.check_output([
                        'git', '-c', 'user.name=CI test', '-c', 'user.email=ci@example.invalid', *args
                    ], cwd=root, text=True).strip()

                git('init', '-q')
                (root / 'tools').mkdir()
                router = root / 'tools/ci_changes.py'
                if has_base_router:
                    shutil.copy(ROUTER, router)
                git('add', '.'); git('commit', '--allow-empty', '-qm', 'base')
                base = git('rev-parse', 'HEAD')
                router.write_text('print("lua=false\\npython=false\\npackage=false\\nworkflows=false")\n')
                (root / 'control.lua').write_text('return (\n')
                git('add', '.'); git('commit', '-qm', 'broken Lua with disabled router')
                output = root / 'outputs'
                scratch = root / 'scratch'
                scratch.mkdir()
                subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', command], cwd=root, check=True,
                               env={**os.environ, 'BASE': base, 'GITHUB_OUTPUT': str(output),
                                    'RUNNER_TEMP': str(scratch)})
                self.assertEqual(set(output.read_text().splitlines()), {
                    'lua=true', 'python=true', 'package=true', 'workflows=true'
                })

    @unittest.skipUnless(shutil.which('luac5.2'), 'Lua workflow installs the required Lua 5.2 compiler')
    def test_lua_workflow_checks_option_like_names(self):
        with tempfile.TemporaryDirectory(prefix='quinityn-lua-option-') as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output([
                    'git', '-c', 'user.name=CI test', '-c', 'user.email=ci@example.invalid', *args
                ], cwd=root, text=True).strip()

            git('init', '-q')
            shutil.copy(ROUTER.parents[1] / '.luacheckrc', root / '.luacheckrc')
            git('add', '.'); git('commit', '-qm', 'base')
            base = git('rev-parse', 'HEAD')
            (root / '-generated.lua').write_text('return true\n')
            git('add', '.'); git('commit', '-qm', 'option-like Lua name')
            for name in ('Select Lua files for this event', 'Check Lua syntax'):
                subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', workflow_block('lua.yml', name)],
                               cwd=root, env={**os.environ, 'BASE': base, 'EVENT_NAME': 'pull_request'}, check=True)

    def test_lua_workflow_selects_type_changes(self):
        selection = workflow_block('lua.yml', 'Select Lua files for this event')
        for starts_as_symlink in (False, True):
            with self.subTest(starts_as_symlink=starts_as_symlink), \
                    tempfile.TemporaryDirectory(prefix='quinityn-ci-type-') as directory:
                root = Path(directory)

                def git(*args):
                    return subprocess.check_output([
                        'git', '-c', 'user.name=CI test', '-c', 'user.email=ci@example.invalid', *args
                    ], cwd=root, text=True).strip()

                git('init', '-q')
                (root / 'docs').mkdir()
                (root / 'docs/source').write_text('return true\n')
                (root / 'untouched.lua').write_text('return true\n')
                lua = root / 'control.lua'
                if starts_as_symlink:
                    lua.symlink_to('docs/source')
                else:
                    lua.write_text('return true\n')
                git('add', '.'); git('commit', '-qm', 'base')
                base = git('rev-parse', 'HEAD')
                lua.unlink()
                if starts_as_symlink:
                    lua.write_text('invalid Lua source\n')
                else:
                    lua.symlink_to('docs/source')
                    (root / 'docs/source').write_text('invalid Lua source\n')
                git('add', '.'); git('commit', '-qm', 'change Lua file type')
                self.assertIn('T\tcontrol.lua', git('diff', '--name-status', base, 'HEAD').splitlines())
                routed = subprocess.check_output(
                    [sys.executable, str(ROUTER), '--base', base], cwd=root, text=True
                ).splitlines()
                self.assertIn('lua=true', routed)
                for event in ('pull_request', 'push'):
                    subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', selection], cwd=root,
                                   env={**os.environ, 'BASE': base, 'EVENT_NAME': event}, check=True)
                    self.assertEqual((root / '.cache/ci-lua-files').read_bytes(),
                                     b'control.lua\0' if event == 'pull_request'
                                     else b'control.lua\0untouched.lua\0')

    def test_lua_workflow_pr_and_push_manifests(self):
        selection = workflow_block('lua.yml', 'Select Lua files for this event')
        with tempfile.TemporaryDirectory(prefix='quinityn-lua-manifest-') as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output([
                    'git', '-c', 'user.name=CI test', '-c', 'user.email=ci@example.invalid', *args
                ], cwd=root, text=True).strip()

            def select(base, event):
                subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', selection], cwd=root,
                               env={**os.environ, 'BASE': base, 'EVENT_NAME': event}, check=True)
                return set(filter(None, (root / '.cache/ci-lua-files').read_bytes().split(b'\0')))

            git('init', '-q')
            for name in ('untouched.lua', 'deleted.lua', 'old.lua'):
                (root / name).write_text('return true\n')
            git('add', '.'); git('commit', '-qm', 'base')
            # Lint/formatter/toolchain changes must check the full baseline on both events.
            for config in ('.luacheckrc', '.stylua.toml', '.github/workflows/lua.yml'):
                base = git('rev-parse', 'HEAD')
                (root / config).parent.mkdir(parents=True, exist_ok=True)
                (root / config).write_text('# manifest fixture\n')
                git('add', '.'); git('commit', '-qm', 'configuration')
                for event in ('pull_request', 'push'):
                    self.assertEqual(select(base, event),
                                     {b'untouched.lua', b'deleted.lua', b'old.lua'})
            base = git('rev-parse', 'HEAD')
            unusual = 'new file\nwith $shell; characters.lua'
            git('mv', 'old.lua', unusual)
            git('rm', 'deleted.lua')
            (root / '-added.lua').write_text('return false\n')
            (root / 'untracked.lua').write_text('return true\n')
            git('add', '--', '-added.lua'); git('commit', '-qm', 'rename, delete and add')
            self.assertEqual(select(base, 'pull_request'), {os.fsencode(unusual), b'-added.lua'})
            self.assertEqual(select(base, 'push'),
                             {os.fsencode(unusual), b'-added.lua', b'untouched.lua'})
            for event in ('pull_request', 'push'):
                failed = subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', selection],
                                        cwd=root, capture_output=True,
                                        env={**os.environ, 'BASE': 'missing-revision', 'EVENT_NAME': event})
                self.assertNotEqual(failed.returncode, 0)

    def test_surface_selection(self):
        cases = [
            (['control.lua'], {'lua', 'package'}),
            (['prototypes/new/module.lua'], {'lua', 'package'}),
            (['tests/runtime.lua'], {'lua'}),
            (['tests/prototypes.py', 'tools/test.py'], {'python'}),
            (['tools/package.py', 'tools/validate_package.py'], {'python', 'package'}),
            (['info.json', 'locale/en/quinityn.cfg', 'graphics/new.png'], {'package'}),
            (['README.md', 'NOTICE', 'graphics/README.md'], {'package'}),
            (['docs/development.md', 'AGENTS.md', 'CONTRIBUTING.md'], set()),
            (['docs/guides/progression.md'], {'python'}),
            (['docs/contributing/validation.md'], {'python'}),
            (['.gitignore', '.github/CODEOWNERS', 'build/generated.txt'], set()),
            (['.luacheckrc', '.stylua.toml'], {'lua'}),
            (['.ruff.toml'], {'python'}),
            (['.github/workflows/lua.yml'], {'lua', 'workflows'}),
            (['.github/workflows/python.yml'], {'python', 'workflows'}),
            (['.github/workflows/package.yml'], {'package', 'workflows'}),
            (['.github/workflows/workflows.yml'], {'workflows'}),
            (['.github/release-please-config.json'], {'python', 'package'}),
            (['.github/release-please-manifest.json', '.github/version.txt'], {'python', 'package'}),
            (['.github/workflows/release.yml', '.github/workflows/publish.yml',
              '.github/workflows/nightly.yml'], {'python', 'package', 'workflows'}),
            (['.github/workflows/ci.yml'], {'lua', 'python', 'package', 'workflows'}),
            (['tools/ci_changes.py'], {'lua', 'python', 'package', 'workflows'}),
            (['control.lua', 'tools/test.py'], {'lua', 'python', 'package'}),
            ([], set()),
        ]
        for paths, expected in cases:
            with self.subTest(paths=paths):
                self.assertEqual({name for name, enabled in classify(paths).items() if enabled}, expected)

    def test_complete_git_diff_and_path_changes(self):
        with tempfile.TemporaryDirectory(prefix='quinityn-ci-') as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output([
                    'git', '-c', 'user.name=CI test', '-c', 'user.email=ci@example.invalid', *args
                ], cwd=root, text=True).strip()

            def route(base):
                result = subprocess.check_output(
                    [sys.executable, str(ROUTER), '--base', base], cwd=root, text=True
                )
                return {line.split('=')[0] for line in result.splitlines() if line.endswith('=true')}

            git('init', '-q')
            git('commit', '--allow-empty', '-qm', 'base')
            base = git('rev-parse', 'HEAD')
            (root / 'docs').mkdir()
            for index in range(3500):
                (root / 'docs' / f'{index:04}.md').write_text('documentation\n')
            git('add', '.'); git('commit', '-qm', 'large docs-only change')
            self.assertEqual(route(base), set())
            (root / 'tests').mkdir()
            lua = root / 'tests/late file\nwith whitespace.lua'
            lua.write_text('return true\n')
            git('add', '.'); git('commit', '-qm', 'Lua beyond the filtered file-list cap')
            self.assertEqual(route(base), {'lua'})
            previous = git('rev-parse', 'HEAD')
            git('mv', str(lua.relative_to(root)), 'tools-renamed.py')
            git('commit', '-qm', 'cross-surface rename')
            self.assertEqual(route(previous), {'lua', 'python', 'package'})
            previous = git('rev-parse', 'HEAD')
            git('rm', 'tools-renamed.py'); git('commit', '-qm', 'delete')
            self.assertEqual(route(previous), {'python', 'package'})
            failed = subprocess.run([sys.executable, str(ROUTER), '--base', 'missing-revision'],
                                    cwd=root, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual(failed.stdout, '')


class GuideChapterCountTests(unittest.TestCase):
    def test_guide_chapter_counts_match(self):
        guide_chapter_counts(ROUTER.parents[1])

    def test_wrapped_guide_sentence_still_counts(self):
        # Fixed text, independent of where the live guide happens to wrap.
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory)
            (copy / 'tests').mkdir()
            (copy / 'docs/guides').mkdir(parents=True)
            (copy / 'docs/contributing').mkdir(parents=True)
            (copy / 'tests/prototypes.py').write_text('assert len(tips)==145\n')
            (copy / 'docs/contributing/validation.md').write_text(
                'and 145 native guide\nentries explain the progression.\n'
            )
            guide = copy / 'docs/guides/progression.md'
            for sentence in (
                'through **145 Tips and\nTricks chapters**, which appear.\n',
                'through **145 Tips and Tricks\nchapters**, which appear.\n',
            ):
                guide.write_text(sentence)
                self.assertEqual(guide_chapter_counts(copy), 145)
            guide.write_text('through **144 Tips and\nTricks chapters**, which appear.\n')
            with self.assertRaises(AssertionError):
                guide_chapter_counts(copy)


if __name__ == '__main__':
    unittest.main()
