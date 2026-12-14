#!/usr/bin/env python3
"""Regressions for CI routing, Lua selection, guide chapters and sprite layers.

No game or dependency mods are loaded. docs/test-results.txt is the archived
2026-10-07 log, not a live chapter count, so the count check below does not read it.
"""
from pathlib import Path, PurePosixPath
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

# Match the marked number in both docs so their prose can be edited freely.
MARKED_CHAPTER_COUNT = re.compile(r'<!-- guide-chapter-count -->([0-9]+)<!-- /guide-chapter-count -->')
GUIDE_CHAPTER_COUNTS = (
    ('tests/prototypes.py', re.compile(r'assert len\(tips\)\s*==\s*(\d+)')),
    ('docs/guides/progression.md', MARKED_CHAPTER_COUNT),
    ('docs/contributing/validation.md', MARKED_CHAPTER_COUNT),
)


def guide_chapter_counts(root):
    """Return the chapter count shared by the prototype test and the two docs."""
    counts = {}
    for path, pattern in GUIDE_CHAPTER_COUNTS:
        found = [int(value) for value in pattern.findall((root / path).read_text())]
        if len(found) != 1:
            raise AssertionError(
                f'{path}: expected one guide-chapter count, found {found}. '
                'Use assert len(tips)==N in the prototype test and '
                '<!-- guide-chapter-count -->N<!-- /guide-chapter-count --> in the docs.'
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
            (['info.json', 'locale/en/quinityn.cfg', 'graphics/new.png'], {'python', 'package'}),
            (['locale/de/quinityn.cfg'], {'python', 'package'}),
            (['README.md', 'NOTICE', 'graphics/README.md'], {'package'}),
            (['docs/development.md', 'AGENTS.md', 'CONTRIBUTING.md'], set()),
            (['docs/guides/progression.md'], {'python'}),
            (['docs/contributing/validation.md'], {'python'}),
            (['docs/test-results.txt'], {'python'}),
            (['docs/README.md'], {'python'}),
            (['prototypes/sprite_layer.lua'], {'lua', 'python', 'package'}),
            (['prototypes/production.lua'], {'lua', 'python', 'package'}),
            (['prototypes/enemies.lua'], {'lua', 'python', 'package'}),
            (['prototypes/stomp-a-trons.lua'], {'lua', 'python', 'package'}),
            (['.gitignore', '.github/CODEOWNERS', 'build/generated.txt'], set()),
            (['.luacheckrc', '.stylua.toml'], {'lua'}),
            (['.ruff.toml'], {'python'}),
            (['.github/workflows/lua.yml'], {'lua', 'workflows'}),
            (['.github/workflows/python.yml'], {'python', 'workflows'}),
            (['.github/workflows/package.yml'], {'package', 'workflows'}),
            (['.github/workflows/workflows.yml'], {'workflows'}),
            (['.github/release-please-config.json'], {'python', 'package'}),
            (['.github/release-please-manifest.json', '.github/version.txt'], {'python', 'package'}),
            (['.github/workflows/release.yml'], {'python', 'package', 'workflows'}),
            (['.github/workflows/publish.yml'], {'python', 'package', 'workflows'}),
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

    def test_marked_guide_counts_ignore_prose(self):
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory)
            (copy / 'tests').mkdir()
            (copy / 'docs/guides').mkdir(parents=True)
            (copy / 'docs/contributing').mkdir(parents=True)
            (copy / 'tests/prototypes.py').write_text('assert len(tips)==145\n')
            count_field = '<!-- guide-chapter-count -->145<!-- /guide-chapter-count -->'
            guide = copy / 'docs/guides/progression.md'
            validation = copy / 'docs/contributing/validation.md'
            validation.write_text(f'| Guide coverage | The game has {count_field} entries. |\n')
            for sentence in (
                f'through **{count_field} Tips and\nTricks chapters**, which appear.\n',
                f'through **{count_field} Tips and Tricks\nchapters**, which appear.\n',
                f'There are {count_field} chapters in the game.\n',
            ):
                guide.write_text(sentence)
                self.assertEqual(guide_chapter_counts(copy), 145)

            for doc in (guide, validation):
                original = doc.read_text()
                for field, error in (
                    (count_field.replace('145', '144'), 'Guide chapter counts diverged'),
                    ('145', 'expected one guide-chapter count'),
                    (f'{count_field} {count_field}', 'expected one guide-chapter count'),
                ):
                    with self.subTest(doc=doc.name, field=field):
                        doc.write_text(original.replace(count_field, field))
                        with self.assertRaisesRegex(AssertionError, error):
                            guide_chapter_counts(copy)
                doc.write_text(original)


ARCHIVE_BANNER = 'Archived snapshot, not the current validation run.\n'
ARCHIVE_LOG = 'docs/test-results.txt'
ARCHIVE_DOC_MAX_BYTES = 2_000_000
MARKDOWN_LINK = re.compile(
    r'\[[^\]]*\]\(\s*(<[^<>\s]+>|[^)\s]+)(?:\s+(?:"[^"]*"|\'[^\']*\'|\([^)]*\)))?\s*\)'
)
FENCED_CODE_BLOCK = re.compile(r'^(?:```|~~~).*$[\s\S]*?^(?:```|~~~)\s*$', re.MULTILINE)
INLINE_CODE = re.compile(r'`[^`\n]+`')
HTML_COMMENT = re.compile(r'<!--[\s\S]*?-->')


def non_rendered_spans(text):
    spans = []
    for pattern in (FENCED_CODE_BLOCK, INLINE_CODE, HTML_COMMENT):
        spans.extend(match.span() for match in pattern.finditer(text))
    return spans


def overlaps(span, spans):
    start, end = span
    return any(start < masked_end and end > masked_start for masked_start, masked_end in spans)


def resolve_doc_link(doc, target):
    if target.startswith('<') and target.endswith('>'):
        target = target[1:-1]
    target = target.split('#', 1)[0].split('?', 1)[0]
    if not target or '://' in target or target.startswith('mailto:') or target.startswith('//'):
        return None
    combined = PurePosixPath(target) if target.startswith('/') else PurePosixPath(doc).parent / target
    parts = []
    for part in combined.parts:
        if part == '..':
            if not parts:
                return None
            parts.pop()
        elif part != '.':
            parts.append(part)
    return '/'.join(parts).lstrip('/')


def archive_doc_links(doc, text):
    links = []
    for paragraph in re.split(r'\n[ \t]*\n', text):
        masked = non_rendered_spans(paragraph)
        for match in MARKDOWN_LINK.finditer(paragraph):
            if overlaps(match.span(), masked):
                continue
            if match.start() > 0 and paragraph[match.start() - 1] == '!':
                continue
            links.append(resolve_doc_link(doc, match.group(1)))
    return links


def read_archive_doc(root, path):
    doc = root / path
    if doc.is_symlink():
        raise AssertionError(f'{path} must be a regular file, not a symlink')
    data = doc.read_bytes()
    if len(data) > ARCHIVE_DOC_MAX_BYTES:
        raise AssertionError(f'{path} exceeds {ARCHIVE_DOC_MAX_BYTES} bytes')
    text = data.decode()
    return text.replace('\r\n', '\n').replace('\r', '\n')


def require_archive_link(doc, text):
    # Match inside each paragraph. A "[" above a blank line must not swallow the link below it.
    links = archive_doc_links(doc, text)
    if ARCHIVE_LOG not in links:
        raise AssertionError(
            f'{doc} must contain a complete inline link to {ARCHIVE_LOG}, including the closing parenthesis. '
            'A destination without ")" stays plain text. '
            'That file is the 2026-10-07 log, hand-edited through #49. '
            'At bd2434a (#60) it still said 125 guide chapters while tests/prototypes.py asserted 140. '
            'Point the link at the archived log and run tools/test.py for a current result.'
        )


def check_archived_test_log(log, readme, validation):
    if not log.startswith(ARCHIVE_BANNER):
        raise AssertionError(
            'docs/test-results.txt must start with "Archived snapshot, not the current validation run." '
            'It is the 2026-10-07 log, hand-edited through #49. Later PRs, including #60, left it saying '
            '125 guide chapters while tests/prototypes.py moved on. Do not present it as the live result; '
            'run tools/test.py.'
        )
    require_archive_link('docs/README.md', readme)
    require_archive_link('docs/contributing/validation.md', validation)


def archived_test_log(root):
    check_archived_test_log(
        read_archive_doc(root, 'docs/test-results.txt'),
        read_archive_doc(root, 'docs/README.md'),
        read_archive_doc(root, 'docs/contributing/validation.md'),
    )


class ArchivedTestLogTests(unittest.TestCase):
    def test_engine_log_stays_an_archived_snapshot(self):
        archived_test_log(ROUTER.parents[1])

    def test_current_run_instructions_can_name_tools_test(self):
        readme = 'To record the current run, use `tools/test.py`.\n[Engine log](test-results.txt)\n'
        validation = (
            'To record the current run, use `tools/test.py`.\n'
            '[Engine log](../test-results.txt)\n'
        )
        check_archived_test_log(ARCHIVE_BANNER, readme, validation)

    def test_archive_link_must_resolve_to_the_log(self):
        readme = '[Archived engine-test log](not-the-log.txt)\n'
        validation = '[Archived engine-test log](../test-results.txt)\n'
        with self.assertRaisesRegex(AssertionError, 'docs/test-results.txt'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '[Engine log](test-results.txt)\n'
        validation = 'Archived engine-test log\n'
        with self.assertRaisesRegex(AssertionError, 'docs/test-results.txt'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '[Engine log](test-results.txt\n'
        validation = '[Engine log](../test-results.txt)\n'
        with self.assertRaisesRegex(AssertionError, 'closing parenthesis'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '[Engine log](test-results.txt\n\n)\n'
        with self.assertRaisesRegex(AssertionError, 'closing parenthesis'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '[Engine log](test-results.txt "October\n\n2026")\n'
        with self.assertRaisesRegex(AssertionError, 'closing parenthesis'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '[Engine log](test-results.txt "October 2026 snapshot")\n'
        validation = '[Engine log]( ../test-results.txt )\n'
        check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = 'See the [bracket.\n\n[Engine log](test-results.txt)\n'
        validation = '[Engine log](../test-results.txt)\n'
        check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '[Engine log](test-results.txt?plain=1)\n'
        validation = '[Engine log](../test-results.txt)\n'
        check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '[Engine log](//example.com/docs/test-results.txt)\n'
        validation = '[Engine log](../test-results.txt)\n'
        with self.assertRaisesRegex(AssertionError, 'docs/test-results.txt'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '[Engine log](../../../../docs/test-results.txt)\n'
        with self.assertRaisesRegex(AssertionError, 'docs/test-results.txt'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = '```\n[Engine log](test-results.txt)\n```\n'
        validation = '[Engine log](../test-results.txt)\n'
        with self.assertRaisesRegex(AssertionError, 'docs/test-results.txt'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)
        readme = 'Use `test-results.txt` and [Engine log](test-results.txt)\n'
        validation = 'See `../test-results.txt` in [Engine log](../test-results.txt)\n'
        check_archived_test_log(ARCHIVE_BANNER, readme, validation)

    def test_dropping_the_archive_banner_fails(self):
        # The file's original first line, still present at bd2434a (#60).
        historical = 'Quinityn 0.1.0 development; Factorio 2.1.21 + Space Age\n'
        readme = '[Engine log](test-results.txt)\n'
        validation = '[Engine log](../test-results.txt)\n'
        with self.assertRaisesRegex(AssertionError, 'Archived snapshot'):
            check_archived_test_log(historical, readme, validation)

    def test_crlf_archive_docs_normalize_like_read_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / 'docs'
            (docs / 'contributing').mkdir(parents=True)
            banner_line = ARCHIVE_BANNER.rstrip('\n')
            (docs / 'test-results.txt').write_bytes(f'{banner_line}\r\nFactorio 2.1.21\r\n'.encode())
            (docs / 'README.md').write_bytes(
                b'To record the current run, use `tools/test.py`.\r\n[Engine log](test-results.txt)\r\n'
            )
            (docs / 'contributing/validation.md').write_bytes(
                b'[Archived engine-test log](../test-results.txt)\r\n'
            )
            archived_test_log(root)

    def test_html_comment_between_label_and_destination_is_not_a_link(self):
        readme = '[Engine log]<!-- archive -->(test-results.txt)\n'
        validation = '[Engine log](../test-results.txt)\n'
        with self.assertRaisesRegex(AssertionError, 'docs/test-results.txt'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)

    def test_html_comment_inside_destination_cannot_supply_link_title(self):
        readme = '[Engine log](test-results.txt<!-- archive -->"October 2026 snapshot")\n'
        validation = '[Engine log](../test-results.txt)\n'
        with self.assertRaisesRegex(AssertionError, 'docs/test-results.txt'):
            check_archived_test_log(ARCHIVE_BANNER, readme, validation)


# The #41 graphics walk treated a layer as a sprite only when it also had width
# or size, so filename-only Cimota layers stayed untinted (cd7c6f7).
WIDTH_AND_SIZE_FILTER = re.compile(
    r'\(value\.filename or value\.filenames or value\.stripes\)\s*and\s*\(value\.width or value\.size\)'
)
def reject_width_and_size_sprite_filter(path, text):
    if WIDTH_AND_SIZE_FILTER.search(text):
        raise AssertionError(
            f'{path}: sprite detection required width or size, so a visible layer with only '
            'filename, filenames, or stripes stayed untinted (#41, cd7c6f7). '
            'Call sprite_layer(value) from prototypes/sprite_layer.lua. '
            'Only prototypes/enemies.lua may call sprite_layer(value, true), because that walk also meets sounds.'
        )


def sprite_layer_contract(root):
    """Reject the cd7c6f7 width-or-size filter in source; walks prove tint behavior."""
    for path in root.rglob('*.lua'):
        if {'build', '.git'} & set(path.parts):
            continue
        reject_width_and_size_sprite_filter(path.relative_to(root).as_posix(), path.read_text())


WALK_MARKERS = {
    'cimota': ('prototypes/production.lua', 'local separator = copy(', ('tint_visible_sprites',)),
    'enemies': (
        'prototypes/enemies.lua',
        'for _, size in ipairs({ "small", "medium", "big", "behemoth" }) do',
        ('tint_visuals',),
    ),
    'stomp': ('prototypes/stomp-a-trons.lua', 'for _, variant in ipairs(variants) do', ('half_graphics', 'sprites')),
}

UNTINTED = (
    'stayed untinted. A visible layer with only filename, filenames, or stripes must still be tinted '
    '(#41, cd7c6f7). Call sprite_layer(value) and do not also require width or size. '
    'Width and size belong only in sprite_layer(value, true), which is the enemy walk.'
)


def lua_long(source):
    eq = '='
    while f']{eq}]' in source:
        eq += '='
    return f'[{eq}[{source}]{eq}]'


def export_walk(source, marker, names):
    at = source.find(marker)
    if at < 0:
        raise AssertionError(
            f'sprite walk loader could not find {marker!r}. '
            'The Cimota, stomp, and enemy walks must stay loadable so a width-or-size filter fails the tint check '
            '(#41, cd7c6f7).'
        )
    prefix = source[:at]
    for name in names:
        needle = f'local function {name}'
        if needle not in prefix:
            raise AssertionError(
                f'{needle} is missing above {marker!r}. '
                'The walk has to stay a Lua function the tint check can run (#41, cd7c6f7).'
            )
        prefix = prefix.replace(needle, f'function {name}', 1)
    return prefix


def sprite_walk_program(root, parts):
    loads = []
    for part in parts:
        path, marker, names = WALK_MARKERS[part]
        prefix = export_walk((root / path).read_text(), marker, names)
        loads.append(f'load_walk({lua_long(prefix)})')
    helper = ''
    if (root / 'prototypes/sprite_layer.lua').is_file():
        helper = textwrap.dedent(f"""\
            local sprite_layer = require("prototypes.sprite_layer")
            if not sprite_layer({{ filename = "visible-only.png" }})
                or not sprite_layer({{ filenames = {{ "sheet.png" }} }})
                or not sprite_layer({{ stripes = {{ {{}} }} }}) then
              error("{UNTINTED}", 0)
            end
            if sprite_layer({{ filename = "sound.ogg" }}, true) then
              error("sprite_layer(value, true) accepted a filename-only sound. "
                .. "The enemy walk uses that flag because sounds also have a filename (#41, cd7c6f7).", 0)
            end
            if not sprite_layer({{ filename = "body.png", width = 1 }}, true) then
              error("sprite_layer(value, true) rejected a layer that has a width (#41, cd7c6f7).", 0)
            end
            """)
    checks = []
    if 'cimota' in parts:
        checks.append(textwrap.dedent(f"""\
            local expected_cimota = {{ 0.8, 0.45, 1 }}
            local function same_tint(got, want, label)
              if type(got) ~= "table" then
                error(label .. " {UNTINTED}", 0)
              end
              for i = 1, 3 do
                if math.abs((got[i] or 0) - want[i]) > 1e-6 then
                  error(label .. " used the wrong tint (#41, cd7c6f7).", 0)
                end
              end
            end
            local function expect_cimota(layer, label)
              tint_visible_sprites(layer)
              same_tint(layer.tint, expected_cimota, label)
            end
            expect_cimota({{ filename = "visible-only.png" }}, "Cimota filename layer")
            expect_cimota({{ filenames = {{ "sheet.png" }} }}, "Cimota filenames layer")
            expect_cimota({{ stripes = {{ {{ filename = "stripe.png", width_in_frames = 1, height_in_frames = 1 }} }} }}, "Cimota stripes layer")
            local nested = {{ layers = {{ {{ filename = "nested.png" }} }} }}
            tint_visible_sprites(nested)
            same_tint(nested.layers[1].tint, expected_cimota, "nested Cimota filename layer")
            local shadow = {{ filename = "shadow.png", draw_as_shadow = true }}
            tint_visible_sprites(shadow)
            if shadow.tint ~= nil then
              error("Cimota walk tinted a shadow. Shadows stay untinted.", 0)
            end
            """))
    if 'enemies' in parts:
        checks.append(textwrap.dedent("""\
            local sound = { filename = "step.ogg" }
            tint_visuals(sound)
            if sound.tint ~= nil then
              error("a filename-only sound was tinted. prototypes/enemies.lua must call "
                .. "sprite_layer(value, true) because that walk meets sounds, which also have a filename "
                .. "(#41, cd7c6f7).", 0)
            end
            -- royal_violet + violet_tint() on a white source (prototypes/enemies.lua)
            local expected_violet = { 112 / 184, 64 / 184, 1 }
            local function expect_violet(got, label)
              if type(got) ~= "table" then
                error(label, 0)
              end
              for i = 1, 3 do
                if math.abs((got[i] or 0) - expected_violet[i]) > 1e-6 then
                  error(label .. " used the wrong violet tint (#41, cd7c6f7).", 0)
                end
              end
            end
            local body = { filename = "body.png", width = 1 }
            tint_visuals(body)
            expect_violet(body.tint, "enemy walk left a dimensioned sprite untinted")
            local particle = { type = "create-particle" }
            tint_visuals(particle)
            expect_violet(particle.tint, "enemy walk stopped tinting create-particle effects")
            """))
    if 'stomp' in parts:
        checks.append(textwrap.dedent(f"""\
            local function expect_stomp(layer, label)
              local edited = nil
              sprites(layer, function(sprite)
                if edited ~= nil then
                  error(label .. " tinted a nested record after the enclosing layer. "
                    .. "Stripe records are not sprites (#41, cd7c6f7).", 0)
                end
                edited = sprite
                sprite.tint = {{ 1, 1, 1 }}
              end)
              if edited ~= layer then
                error(label .. " {UNTINTED} Tint the enclosing layer. "
                  .. "A tint on a nested stripe record does not count.", 0)
              end
            end
            expect_stomp({{ filename = "torso.png" }}, "stomp filename layer")
            expect_stomp({{ filenames = {{ "torso.png" }} }}, "stomp filenames layer")
            local striped = {{ stripes = {{ {{ filename = "torso.png" }} }} }}
            expect_stomp(striped, "stomp stripes layer")
            if striped.stripes[1].tint ~= nil then
              error("stomp walk tinted a stripe record. Stripe records are not sprites (#41, cd7c6f7).", 0)
            end
            local shadow = {{ filename = "shadow.png", draw_as_shadow = true }}
            local shadow_edited = false
            sprites(shadow, function()
              shadow_edited = true
            end)
            if shadow_edited then
              error("stomp walk tinted a shadow. Shadows stay untinted.", 0)
            end
            local leg = {{ filename = "leg.png" }}
            half_graphics(leg)
            if leg.scale ~= 0.5 then
              error("stomp half_graphics filename layer {UNTINTED}", 0)
            end
            """))
    return (
        f'package.path = {lua_long(str(root))} .. "/?.lua;" .. package.path\n'
        'table.deepcopy = function(value) return value end\n'
        'data = { extend = function() end }\n'
        'package.preload.util = function() return {} end\n'
        'local function load_walk(source)\n'
        '  local chunk, err = load(source, "sprite-walk", "t")\n'
        '  if not chunk then error(err) end\n'
        '  chunk()\n'
        'end\n'
        + '\n'.join(loads)
        + '\n'
        + helper
        + '\n'.join(checks)
    )


def run_sprite_walks(root, parts=('cimota', 'enemies', 'stomp')):
    lua = shutil.which('lua5.2')
    if lua is None:
        raise AssertionError(
            'lua5.2 is required to run the sprite walks. '
            'A source scan misses a width-or-size check written after sprite_layer(value) (#41, cd7c6f7).'
        )
    result = subprocess.run(
        [lua, '-'], input=sprite_walk_program(root, parts), capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise AssertionError((result.stderr or result.stdout).strip())


class SpriteLayerTests(unittest.TestCase):
    def test_graphics_walks_use_the_shared_sprite_layer(self):
        sprite_layer_contract(ROUTER.parents[1])

    def test_walks_tint_layers_that_have_no_dimensions(self):
        run_sprite_walks(ROUTER.parents[1])

    def test_width_and_size_filter_is_the_rejected_cimota_walk(self):
        # prototypes/production.lua at cd7c6f7^ (PR #41), before filename-only layers counted.
        historical = (
            'local is_sprite = (value.filename or value.filenames or value.stripes) '
            'and (value.width or value.size)\n'
        )
        with self.assertRaisesRegex(AssertionError, 'cd7c6f7'):
            reject_width_and_size_sprite_filter('prototypes/production.lua', historical)

    def test_historical_cimota_walk_leaves_filename_only_layers_untinted(self):
        # tint_visible_sprites from prototypes/production.lua at cd7c6f7^ (PR #41).
        historical = textwrap.dedent("""\
            local primitive_tint = { 0.8, 0.45, 1 }
            local function tint_visible_sprites(value)
              if type(value) ~= "table" then
                return
              end
              local is_sprite = (value.filename or value.filenames or value.stripes) and (value.width or value.size)
              if is_sprite then
                if value.draw_as_shadow or value.draw_as_light or value.draw_as_glow then
                  return
                end
                value.tint = { primitive_tint[1], primitive_tint[2], primitive_tint[3] }
              end
              for key, child in pairs(value) do
                if key ~= "tint" then
                  tint_visible_sprites(child)
                end
              end
            end
            local separator = nil
            """)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'prototypes').mkdir()
            (root / 'prototypes/production.lua').write_text(historical)
            with self.assertRaisesRegex(AssertionError, 'cd7c6f7'):
                run_sprite_walks(root, ('cimota',))

    def test_dimension_check_after_sprite_layer_leaves_layers_untinted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proto = root / 'prototypes'
            proto.mkdir()
            repo = ROUTER.parents[1]
            shutil.copy(repo / 'prototypes/sprite_layer.lua', proto / 'sprite_layer.lua')
            production = (repo / 'prototypes/production.lua').read_text().replace(
                'if sprite_layer(value) then',
                'if sprite_layer(value) and (value.width or value.size) then',
                1,
            )
            (proto / 'production.lua').write_text(production)
            with self.assertRaisesRegex(AssertionError, 'cd7c6f7'):
                run_sprite_walks(root, ('cimota',))

    def test_helper_that_always_requires_dimensions_leaves_layers_untinted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proto = root / 'prototypes'
            proto.mkdir()
            repo = ROUTER.parents[1]
            module = (repo / 'prototypes/sprite_layer.lua').read_text().replace(
                'return true', 'return value.width or value.size or false', 1,
            )
            (proto / 'sprite_layer.lua').write_text(module)
            shutil.copy(repo / 'prototypes/production.lua', proto / 'production.lua')
            with self.assertRaisesRegex(AssertionError, 'cd7c6f7'):
                run_sprite_walks(root, ('cimota',))

    def test_enemy_walk_without_the_sound_flag_tints_filename_only_sounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proto = root / 'prototypes'
            proto.mkdir()
            repo = ROUTER.parents[1]
            shutil.copy(repo / 'prototypes/sprite_layer.lua', proto / 'sprite_layer.lua')
            enemies = (repo / 'prototypes/enemies.lua').read_text().replace(
                'sprite_layer(value, true)', 'sprite_layer(value)', 1,
            )
            (proto / 'enemies.lua').write_text(enemies)
            with self.assertRaisesRegex(AssertionError, 'filename-only sound'):
                run_sprite_walks(root, ('enemies',))

    def test_stomp_descent_into_a_stripe_record_does_not_count_as_tint(self):
        broken = textwrap.dedent("""\
            local function half_graphics(value)
              if type(value) ~= "table" then
                return
              end
              if value.filename or value.filenames or value.stripes then
                value.scale = (value.scale or 1) * 0.5
              end
            end
            local function sprites(value, edit)
              if type(value) ~= "table" then
                return
              end
              if value.filename or value.filenames or value.stripes then
                if not value.draw_as_shadow then
                  edit(value)
                end
              end
              for _, child in pairs(value) do
                sprites(child, edit)
              end
            end
            for _, variant in ipairs(variants) do
            """)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'prototypes').mkdir()
            (root / 'prototypes/stomp-a-trons.lua').write_text(broken)
            with self.assertRaisesRegex(AssertionError, 'nested record'):
                run_sprite_walks(root, ('stomp',))


if __name__ == '__main__':
    unittest.main()
