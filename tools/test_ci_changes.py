#!/usr/bin/env python3
"""Regressions for CI routing, Lua selection, guide chapters and sprite layers.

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
            (['info.json', 'locale/en/quinityn.cfg', 'graphics/new.png'], {'package'}),
            (['README.md', 'NOTICE', 'graphics/README.md'], {'package'}),
            (['docs/development.md', 'AGENTS.md', 'CONTRIBUTING.md'], set()),
            (['docs/guides/progression.md'], {'python'}),
            (['docs/contributing/validation.md'], {'python'}),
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


# The #41 graphics walk treated a layer as a sprite only when it also had width
# or size, so filename-only Cimota layers stayed untinted (cd7c6f7).
WIDTH_AND_SIZE_FILTER = re.compile(
    r'\(value\.filename or value\.filenames or value\.stripes\)\s*and\s*\(value\.width or value\.size\)'
)
SPRITE_LAYER_MODULE = 'prototypes/sprite_layer.lua'
GRAPHICS_SPRITE_CALLERS = (
    'prototypes/production.lua',
    'prototypes/stomp-a-trons.lua',
)
PLAIN_SPRITE_LAYER = re.compile(r'sprite_layer\(value\)')
DIMENSIONED_SPRITE_LAYER = re.compile(r'sprite_layer\(value,\s*true\)')


def reject_width_and_size_sprite_filter(path, text):
    if WIDTH_AND_SIZE_FILTER.search(text):
        raise AssertionError(
            f'{path}: sprite detection required width or size, so a visible layer with only '
            'filename, filenames, or stripes stayed untinted (#41, cd7c6f7). '
            'Call sprite_layer(value) from prototypes/sprite_layer.lua. '
            'Only prototypes/enemies.lua may call sprite_layer(value, true), because that walk also meets sounds.'
        )


def sprite_layer_contract(root):
    module = (root / SPRITE_LAYER_MODULE).read_text()
    reject_width_and_size_sprite_filter(SPRITE_LAYER_MODULE, module)
    if 'if not (value.filename or value.filenames or value.stripes) then' not in module:
        raise AssertionError(
            f'{SPRITE_LAYER_MODULE} must treat filename, filenames, or stripes as a sprite layer '
            'without requiring width or size (#41, cd7c6f7).'
        )
    if 'if require_dimensions and not (value.width or value.size) then' not in module:
        raise AssertionError(
            f'{SPRITE_LAYER_MODULE} must apply width or size only when require_dimensions is true. '
            'Graphics walks call sprite_layer(value) so filename-only layers still count (#41, cd7c6f7).'
        )
    expected_plain = {'prototypes/production.lua': 1, 'prototypes/stomp-a-trons.lua': 2}
    for path in GRAPHICS_SPRITE_CALLERS:
        text = (root / path).read_text()
        reject_width_and_size_sprite_filter(path, text)
        if DIMENSIONED_SPRITE_LAYER.search(text) or len(PLAIN_SPRITE_LAYER.findall(text)) != expected_plain[path]:
            raise AssertionError(
                f'{path} must call sprite_layer(value) and must not call sprite_layer(value, true). '
                'Requiring dimensions leaves filename-only layers untinted (#41, cd7c6f7).'
            )
        if 'require("prototypes.sprite_layer")' not in text:
            raise AssertionError(f'{path} must require prototypes.sprite_layer')
    enemies = (root / 'prototypes/enemies.lua').read_text()
    reject_width_and_size_sprite_filter('prototypes/enemies.lua', enemies)
    if 'require("prototypes.sprite_layer")' not in enemies:
        raise AssertionError('prototypes/enemies.lua must require prototypes.sprite_layer')
    if len(DIMENSIONED_SPRITE_LAYER.findall(enemies)) != 1 or PLAIN_SPRITE_LAYER.search(enemies):
        raise AssertionError(
            'prototypes/enemies.lua must call sprite_layer(value, true) once. '
            'That walk meets sounds, which also have a filename. '
            'Do not copy it into a graphics-only walk (#41, cd7c6f7).'
        )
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
            local function expect_cimota(layer, label)
              tint_visible_sprites(layer)
              if type(layer.tint) ~= "table" then
                error(label .. " {UNTINTED}", 0)
              end
            end
            expect_cimota({{ filename = "visible-only.png" }}, "Cimota filename layer")
            expect_cimota({{ filenames = {{ "sheet.png" }} }}, "Cimota filenames layer")
            expect_cimota({{ stripes = {{ {{ filename = "stripe.png", width_in_frames = 1, height_in_frames = 1 }} }} }}, "Cimota stripes layer")
            local nested = {{ layers = {{ {{ filename = "nested.png" }} }} }}
            tint_visible_sprites(nested)
            if type(nested.layers[1].tint) ~= "table" then
              error("nested Cimota filename layer {UNTINTED}", 0)
            end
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
            local body = { filename = "body.png", width = 1 }
            tint_visuals(body)
            if type(body.tint) ~= "table" then
              error("enemy walk left a dimensioned sprite untinted.", 0)
            end
            local particle = { type = "create-particle" }
            tint_visuals(particle)
            if type(particle.tint) ~= "table" then
              error("enemy walk stopped tinting create-particle effects.", 0)
            end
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
