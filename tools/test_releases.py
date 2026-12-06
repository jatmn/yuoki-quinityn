#!/usr/bin/env python3
"""Exercise real addon builds and release gates; portal HTTP responses are simulated."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch
import zipfile

import publish_mod
from release_notes import NOTES
import validate_package

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='quinityn-release-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'source'
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns('.git', 'build', '__pycache__'))
        # Stable/upload tests need the last released state even when this suite
        # runs on an ordinary PR containing pending notes. The lifecycle test
        # explicitly adds contributions and exercises their real package path.
        notes = self.root / NOTES
        if notes.is_dir():
            shutil.rmtree(notes)
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        subprocess.run(['git', 'add', '.'], cwd=self.root, check=True)
        self.out = self.root / 'build/dist'
        self.version = json.loads((self.root / 'info.json').read_text())['version']
        self.tag = 'v' + self.version
        self.archive = self.out / f'yuoki-quinityn_{self.version}.zip'
        self.addCleanup(patch.stopall)
        patch.object(validate_package, 'ROOT', self.root).start()
        patch.object(publish_mod, 'ROOT', self.root).start()

    def build(self, *args):
        subprocess.run([sys.executable, 'tools/package.py', *args],
                       cwd=self.root, check=True, capture_output=True)

    def bump(self, version):
        info = self.root / 'info.json'
        data = json.loads(info.read_text())
        data['version'] = version
        info.write_text(json.dumps(data))
        (self.root / '.github/version.txt').write_text(version + '\n')
        (self.root / '.github/release-please-manifest.json').write_text(json.dumps({'.': version}))

    def dated_history(self):
        changelog = self.root / 'changelog.txt'
        lines = changelog.read_text().splitlines(keepends=True)
        if not lines[2].startswith('Date: '):
            lines.insert(2, 'Date: 2026-12-05\n')
            changelog.write_text(''.join(lines))
        return changelog.read_bytes()

    def test_stable_and_nightly_are_installable_and_leave_sources_unchanged(self):
        originals = {name: (self.root / name).read_bytes()
                     for name in ['info.json', 'changelog.txt', '.github/release-please-manifest.json',
                                  'graphics/quinityn-landscape.png']}
        self.build()
        validate_package.validate(self.out, tag=self.tag)
        stable_hash = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.build()
        self.assertEqual(hashlib.sha256(self.archive.read_bytes()).hexdigest(), stable_hash)
        self.build('--nightly')
        validate_package.validate(self.out, nightly=True)
        major, minor, patch_number = map(int, self.version.split('.'))
        version = f'{major}.{minor}.{patch_number + 1}'
        root = f'yuoki-quinityn_{version}/'
        with zipfile.ZipFile(self.out / (root[:-1] + '.zip')) as archive:
            self.assertEqual(json.loads(archive.read(root + 'info.json'))['version'], version)
            notes = archive.read(root + 'changelog.txt')
            self.assertTrue(notes.startswith(('-' * 99 + '\nVersion: ' + version + '\n').encode()))
            self.assertTrue(notes.endswith(originals['changelog.txt']))
            self.assertNotIn(b'updated ci', notes.lower())
            self.assertTrue(all(name.startswith(root) for name in archive.namelist()))
            self.assertFalse(any('/.github/' in name or '/tools/' in name for name in archive.namelist()))
        for path in [self.archive, self.out / (root[:-1] + '.zip')]:
            with self.subTest(archive=path.name), zipfile.ZipFile(path) as archive:
                prefix = path.stem + '/'
                self.assertNotIn(prefix + 'graphics/quinityn-landscape.png', archive.namelist())
                for asset in ['thumbnail.png', 'graphics/icons/quinityn-salvage.png',
                              'graphics/icons/quinityn-science.png', 'graphics/stomp-a-tron-sensors.png']:
                    self.assertEqual(archive.read(prefix + asset), (self.root / asset).read_bytes())
        for name, content in originals.items():
            self.assertEqual((self.root / name).read_bytes(), content)

    def test_wrong_tag_and_changelog_version_block_a_release(self):
        self.build()
        with self.assertRaisesRegex(ValueError, 'Stable tag'):
            validate_package.validate(self.out, tag='v65535.0.0')
        notes = self.root / 'changelog.txt'
        notes.write_text(notes.read_text().replace('Version: ' + self.version, 'Version: 65535.0.0', 1))
        self.build()
        with self.assertRaisesRegex(ValueError, 'top section'):
            validate_package.validate(self.out, tag=self.tag)

    def test_version_records_must_match(self):
        (self.root / '.github/version.txt').write_text('12.34.56\n')
        self.build()
        with self.assertRaisesRegex(ValueError, 'versions must match'):
            validate_package.validate(self.out)

    def test_factorio_changelog_grammar_rejects_bad_release_notes(self):
        good = '-' * 99 + '\nVersion: 0.1.1\n  Bugfixes:\n    - Fixed landing.\n'
        validate_package.validate_changelog(good, '0.1.1')
        cases = [
            good.replace('-' * 99, '-' * 98),
            good.replace('\nVersion', '\n\nVersion'),
            good.replace('0.1.1', '0.1.1.1'),
            good.replace('0.1.1', '0.1.1-nightly'),
            good.replace('0.1.1', '0.1.65536'),
            good.replace('0.1.1', '0.0.0'),
            good.replace('  Bugfixes:', '\tBugfixes:'),
            good.replace('landing.', 'landing. '),
            good.replace('  Bugfixes:\n', ''),
            good + good,
            good + '    - Fixed landing.\n',
        ]
        for text in cases:
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_package.validate_changelog(text, '0.1.1')

    def test_corrupt_zip_metadata_is_rejected_even_with_a_matching_checksum(self):
        self.build()
        with zipfile.ZipFile(self.archive) as archive:
            files = {name: archive.read(name) for name in archive.namelist()}
        files[f'yuoki-quinityn_{self.version}/info.json'] = b'{}'
        with zipfile.ZipFile(self.archive, 'w') as archive:
            for name, content in files.items():
                archive.writestr(name, content)
        checksum = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        (self.out / 'SHA256SUMS').write_text(f'{checksum}  {self.archive.name}\n')
        with self.assertRaisesRegex(ValueError, 'differs from source'):
            validate_package.validate(self.out)

    def portal_release(self):
        return {'releases': [{
            'version': self.version, 'file_name': self.archive.name,
            'sha1': hashlib.sha1(self.archive.read_bytes()).hexdigest(),
        }]}

    def test_portal_upload_and_retry_use_the_exact_validated_zip(self):
        self.build()
        response = self.portal_release()
        with (patch.object(publish_mod, 'find_mod', side_effect=[{'releases': []}, response]),
              patch.object(publish_mod, 'request_json', side_effect=[
                    {'upload_url': 'https://uploads.example.invalid/upload'},
                    {'success': True},
                ]) as request):
            publish_mod.publish(self.out, self.tag, 'test-key', None)
            self.assertEqual(request.call_args_list[0].args[0],
                             'https://mods.factorio.com/api/v2/mods/releases/init_upload')
            self.assertEqual(request.call_args_list[1].kwargs, {'archive': self.archive})
        with (patch.object(publish_mod, 'find_mod', return_value=response),
              patch.object(publish_mod, 'request_json') as request):
            publish_mod.publish(self.out, self.tag, 'test-key', None)
            request.assert_not_called()
            response['releases'][0]['sha1'] = 'different'
            with self.assertRaisesRegex(ValueError, 'different ZIP'):
                publish_mod.publish(self.out, self.tag, 'test-key', None)
            request.assert_not_called()

    def test_upload_and_verification_bypass_the_portal_listing_cache(self):
        self.build()
        cache = {}
        listing = {'releases': []}
        upload_url = 'https://uploads.example.invalid/upload'

        def request(url, fields=None, archive=None, token=None):
            nonlocal listing
            if url.startswith(publish_mod.PORTAL + '/api/mods/'):
                return cache.setdefault(url, listing)
            if url.endswith('/init_upload'):
                return {'upload_url': upload_url}
            self.assertEqual(url, upload_url)
            self.assertEqual(archive, self.archive)
            listing = self.portal_release()
            return {'success': True}

        with (patch.object(publish_mod, 'request_json', side_effect=request),
              patch.object(publish_mod.time, 'monotonic', side_effect=[0, 61])):
            publish_mod.publish(self.out, self.tag, 'test-key', None)
        self.assertEqual(len(cache), 2)

    def test_old_tag_retry_uses_the_workflow_publisher(self):
        def git(*args):
            return subprocess.check_output([
                'git', '-c', 'user.name=Release test', '-c', 'user.email=release@example.invalid',
                '-c', 'commit.gpgSign=false', *args,
            ], cwd=self.root, text=True).strip()

        publisher = self.root / 'tools/publish_mod.py'
        updated_publisher = publisher.read_bytes()
        publisher.write_text("raise SystemExit('Ran the old tagged publisher')\n")
        git('commit', '-qam', 'old release')
        git('-c', 'tag.gpgSign=false', 'tag', self.tag)
        publisher.write_bytes(updated_publisher)
        git('commit', '-qam', 'updated publisher')
        workflow_sha = git('rev-parse', 'HEAD')
        workflow = (self.root / '.github/workflows/publish.yml').read_text()
        git('checkout', '--quiet', '--detach', self.tag)
        self.build()

        # Run the workflow's real publisher with a stubbed listing and no live credential.
        (Path(self.temp.name) / 'sitecustomize.py').write_text(textwrap.dedent("""\
            import io
            import os
            import urllib.request

            def urlopen(request, **_options):
                if not request.full_url.startswith('https://mods.factorio.com/api/mods/yuoki-quinityn?fresh='):
                    raise AssertionError(request.full_url)
                return io.BytesIO(os.environ['TEST_PORTAL_LISTING'].encode())

            urllib.request.urlopen = urlopen
            """))
        section = workflow.split('      - name: Publish to Factorio when connected\n')[1].split('\n      - ', 1)[0]
        script = textwrap.dedent(section.split('        run: |\n')[1])
        result = subprocess.run(
            ['bash', '-e', '-o', 'pipefail', '-c', script], cwd=self.root, capture_output=True, text=True,
            env={**os.environ, 'GITHUB_SHA': workflow_sha, 'TAG': self.tag, 'FACTORIO_API_KEY': 'test-key',
                 'PYTHONPATH': self.temp.name, 'TEST_PORTAL_LISTING': json.dumps(self.portal_release())},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Portal already has this exact release', result.stdout)

    def test_stable_publish_dates_the_zip_from_the_tagged_merge(self):
        changelog = self.root / 'changelog.txt'
        lines = changelog.read_text().splitlines(keepends=True)
        if lines[2].startswith('Date: '):
            del lines[2]
        undated = ''.join(lines)
        changelog.write_text(undated)
        subprocess.run(['git', '-c', 'user.name=Release test', '-c', 'user.email=release@example.invalid',
                        '-c', 'commit.gpgSign=false', 'commit', '-qam', 'release'], cwd=self.root, check=True)
        sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=self.root, text=True).strip()
        bindir = Path(self.temp.name) / 'bin'
        bindir.mkdir()
        gh = bindir / 'gh'
        gh.write_text(textwrap.dedent(f"""\
            #!/bin/sh
            case "$2" in
              "repos/jatmn/yuoki-quinityn/commits/refs/tags/{self.tag}") printf '%s\\n' '{sha}' ;;
              "repos/jatmn/yuoki-quinityn/commits/{sha}/pulls")
                printf '%s\\t%s\\n' '{'0' * 40}' '2026-12-05T23:57:00Z' '{sha}' '2026-12-06T00:02:00Z'
                ;;
              *) exit 1 ;;
            esac
            """))
        gh.chmod(0o755)
        workflow = (self.root / '.github/workflows/publish.yml').read_text()
        script = workflow.split('      - name: Build and validate the tagged addon\n')[1].split('\n      - ', 1)[0]
        script = textwrap.dedent(script.split('        run: |\n')[1])
        runner_env = {**os.environ, 'PATH': str(bindir) + os.pathsep + os.environ['PATH'],
                      'GITHUB_SHA': sha, 'GITHUB_REPOSITORY': 'jatmn/yuoki-quinityn',
                      'RUNNER_TEMP': self.temp.name, 'TAG': self.tag}

        def build_release():
            subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', script],
                           cwd=self.root, env=runner_env, check=True, capture_output=True)
            return self.archive.read_bytes()

        package = build_release()
        with zipfile.ZipFile(io.BytesIO(package)) as archive:
            packaged = archive.read(self.archive.stem + '/changelog.txt').decode()
        lines.insert(2, 'Date: 2026-12-06\n')
        self.assertEqual(packaged, ''.join(lines))
        changelog.write_text(undated)
        self.assertEqual(build_release(), package)
        # The next release PR keeps the published date in its history.
        changelog.write_text(undated)
        major, minor, patch_number = map(int, self.version.split('.'))
        self.bump(f'{major}.{minor}.{patch_number + 1}')
        subprocess.run([sys.executable, 'tools/release_notes.py'], cwd=self.root,
                       env=runner_env, check=True, capture_output=True)
        prepared = changelog.read_text()
        self.assertTrue(prepared.endswith(packaged))
        self.assertNotIn('\nDate: ', prepared.removesuffix(packaged))

    def upload_on_portal_clock(self, clock, listing, read_seconds=0):
        """Upload, then answer verification read n with listing(n) on a simulated clock."""
        clock.update(now=0, reads=-1)  # Read -1 is the pre-upload lookup.

        def find_mod(_name):
            read = clock['reads']
            if read >= 0:
                clock['now'] += read_seconds
            clock['reads'] += 1
            return listing(read)

        def sleep(seconds):
            clock['now'] += seconds

        with (patch.object(publish_mod, 'find_mod', side_effect=find_mod),
              patch.object(publish_mod, 'request_json', side_effect=[
                    {'upload_url': 'https://uploads.example.invalid/upload'},
                    {'success': True},
                ]),
              patch.object(publish_mod.time, 'monotonic', side_effect=lambda: clock['now']),
              patch.object(publish_mod.time, 'sleep', side_effect=sleep)):
            publish_mod.publish(self.out, self.tag, 'test-key', None)

    def test_upload_waits_for_a_lagging_portal_listing(self):
        self.build()
        clock = {}
        listed = self.portal_release()
        self.upload_on_portal_clock(clock, lambda read: listed if read == 2 else {'releases': []})
        self.assertEqual((clock['reads'], clock['now']), (3, 10))
        # A listing that never appears is re-read every 5 seconds for one minute.
        with self.assertRaisesRegex(ValueError, 'verification is pending'):
            self.upload_on_portal_clock(clock, lambda read: {'releases': []})
        self.assertEqual((clock['reads'], clock['now']), (13, 60))
        # Slow reads cannot extend the window: reads start at 0 s and 50 s, none after 60 s.
        with self.assertRaisesRegex(ValueError, 'verification is pending'):
            self.upload_on_portal_clock(clock, lambda read: {'releases': []}, read_seconds=45)
        self.assertEqual((clock['reads'], clock['now']), (2, 95))
        mismatch = self.portal_release()
        mismatch['releases'][0]['sha1'] = 'different'
        with self.assertRaisesRegex(ValueError, 'different ZIP'):
            self.upload_on_portal_clock(clock, lambda read: mismatch if read >= 0 else {'releases': []})
        self.assertEqual((clock['reads'], clock['now']), (1, 0))

    def test_first_portal_publication_requires_explicit_license(self):
        self.build()
        with (patch.object(publish_mod, 'find_mod', return_value=None),
              patch.object(publish_mod, 'request_json') as request):
            with self.assertRaisesRegex(ValueError, 'FACTORIO_LICENSE_ID'):
                publish_mod.publish(self.out, self.tag, 'test-key', None)
            request.assert_not_called()
        with (patch.object(publish_mod, 'find_mod', side_effect=[None, self.portal_release()]),
              patch.object(publish_mod, 'request_json', side_effect=[
                    {'upload_url': 'https://uploads.example.invalid/upload'},
                    {'success': True},
                ]) as request):
            publish_mod.publish(self.out, self.tag, 'test-key', 'custom_123')
            self.assertTrue(request.call_args_list[0].args[0].endswith('/init_publish'))
            self.assertEqual(request.call_args_list[1].args[1]['license'], 'custom_123')

    def test_failed_upload_is_not_reported_as_published(self):
        self.build()
        with (patch.object(publish_mod, 'find_mod', return_value={'releases': []}),
              patch.object(publish_mod, 'request_json', side_effect=[
                    {'upload_url': 'https://uploads.example.invalid/upload'},
                    {'success': False},
                ])):
            with self.assertRaisesRegex(ValueError, 'rejected'):
                publish_mod.publish(self.out, self.tag, 'test-key', None)

    def test_upload_request_contains_zip_bytes_without_forwarding_api_key(self):
        self.build()
        with patch.object(publish_mod.urllib.request, 'urlopen',
                          return_value=io.BytesIO(b'{"success":true}')) as opened:
            publish_mod.request_json('https://uploads.example.invalid/upload',
                                     {'license': 'custom_123'}, archive=self.archive)
        request = opened.call_args.args[0]
        self.assertIsNone(request.get_header('Authorization'))
        self.assertIn(b'name="file"; filename="' + self.archive.name.encode() + b'"', request.data)
        self.assertIn(self.archive.read_bytes(), request.data)
        self.assertIn(b'name="license"\r\n\r\ncustom_123\r\n', request.data)

    def test_separate_pr_notes_are_combined_in_development_and_nightly_zips(self):
        notes = self.root / NOTES
        notes.mkdir(parents=True)
        first = notes / 'a-landing.txt'
        first.write_text('  Bugfixes:\n    - Fixed landing.\n      Saves keep their progress.\n')
        second = notes / 'b-conversion.txt'
        second.write_text('  Features:\n    - New conversion.\n  Bugfixes:\n    - Fixed water.\n')
        subprocess.run(['git', 'add', '--', str(NOTES)], cwd=self.root, check=True)
        changelog = self.root / 'changelog.txt'
        history = changelog.read_bytes()
        info = (self.root / 'info.json').read_bytes()
        major, minor, patch_number = map(int, self.version.split('.'))
        upcoming = f'{major}.{minor}.{patch_number + 1}'
        archive_path = self.out / f'yuoki-quinityn_{upcoming}.zip'
        expected = (
            f"{'-' * 99}\nVersion: {upcoming}\n"
            '  Info:\n    - Development snapshot; see its GitHub release for build details.\n'
            '  Features:\n    - New conversion.\n'
            '  Bugfixes:\n    - Fixed landing.\n      Saves keep their progress.\n    - Fixed water.\n'
        ).encode()
        for nightly in (False, True):
            with self.subTest(nightly=nightly):
                self.build(*(['--nightly'] if nightly else []))
                validate_package.validate(self.out, nightly=nightly)
                with zipfile.ZipFile(archive_path) as archive:
                    self.assertEqual(archive.read(f'yuoki-quinityn_{upcoming}/changelog.txt'), expected + history)
                    self.assertFalse(any('/changelog/unreleased/' in name for name in archive.namelist()))
        self.assertEqual(changelog.read_bytes(), history)
        self.assertEqual((self.root / 'info.json').read_bytes(), info)
        self.assertEqual(sorted(notes.iterdir()), [first, second])
        with self.assertRaisesRegex(ValueError, 'finalize pending player notes'):
            validate_package.validate(self.out, tag='v' + upcoming)

    def test_invalid_or_legacy_player_notes_fail_packaging(self):
        changelog = self.root / 'changelog.txt'
        history = changelog.read_text()
        changelog.write_text('-' * 99 + '\nVersion: Unreleased\n' + history)
        with self.assertRaises(subprocess.CalledProcessError) as error:
            self.build()
        self.assertIn(b'Move Unreleased notes to changelog/unreleased', error.exception.stderr)
        changelog.write_text(history)
        notes = self.root / NOTES
        notes.mkdir(parents=True)
        for body in ('  Bugfixes:\n', '  Bugfixes:\n      No preceding entry.\n', 'Date: 2026-10-08\n',
                     'Version: 0.1.4\n', '  Bugfixes:\n    - Trailing space. \n'):
            with self.subTest(body=body):
                (notes / 'bad.txt').write_text(body)
                with self.assertRaises(subprocess.CalledProcessError) as error:
                    self.build()
                self.assertIn(b'bad.txt:', error.exception.stderr)

    def test_development_only_release_gets_metadata_without_ci_prose(self):
        notes = self.root / 'changelog.txt'
        history = self.dated_history().decode()
        major, minor, patch_number = map(int, self.version.split('.'))
        version = f'{major}.{minor}.{patch_number + 1}'
        self.bump(version)
        for _ in range(2):
            subprocess.run([sys.executable, 'tools/release_notes.py'],
                           cwd=self.root, check=True, capture_output=True)
        content = notes.read_text()
        validate_package.validate_changelog(content, version)
        self.assertTrue(content.endswith(history))
        latest = content.removesuffix(history)
        self.assertNotIn('\nDate: ', latest)
        self.assertIn('No player-facing changes.', latest)

    def test_workflow_finalizes_only_the_matching_repository_branch(self):
        def git(*args):
            return subprocess.check_output(['git', *args], cwd=self.root).decode().strip()

        git('config', 'user.name', 'Release test')
        git('config', 'user.email', 'release@example.invalid')
        notes = self.root / NOTES
        notes.mkdir(parents=True)
        landing = notes / 'landing.txt'
        landing.write_text('  Bugfixes:\n    - Fixed landing.\n')
        history = self.dated_history()
        git('add', '--', str(NOTES), 'changelog.txt')
        git('commit', '-qm', 'feat: test contribution')
        foreign_head = git('rev-parse', 'HEAD')
        info = self.root / 'info.json'
        major, minor, patch_number = map(int, self.version.split('.'))
        version = f'{major}.{minor}.{patch_number + 1}'
        self.bump(version)
        git('add', '.')
        git('commit', '-qm', 'chore(main): release ' + version)
        trusted_head = git('rev-parse', 'HEAD')
        branch = 'release-please--branches--main'
        git('branch', branch)
        remote = Path(self.temp.name) / 'origin.git'
        subprocess.run(['git', 'init', '--bare', '-q', str(remote)], check=True)
        git('remote', 'add', 'origin', str(remote))
        git('push', '-q', 'origin', foreign_head + ':refs/heads/main')
        git('push', '-q', 'origin', branch)
        # Only gh's read-only PR lookup is simulated; checkout, finalization,
        # package validation, commit and fast-forward push are the real workflow.
        fake_bin = Path(self.temp.name) / 'bin'
        fake_bin.mkdir()
        gh = fake_bin / 'gh'
        gh.write_text(textwrap.dedent("""\
            #!/bin/sh
            case " $* " in
              *' --state merged '*)
                # The direct listing can see the merge before GitHub Search indexes it.
                case " $* " in
                  *' --label '*) printf '[]\\n'; exit 0 ;;
                esac
                printf '[{"isCrossRepository":false,"labels":[{"name":"autorelease: tagged"}]},\
                  {"title":"%s","mergeCommit":{"oid":"%s"},"isCrossRepository":false,
                  "labels":[{"name":"autorelease: pending"}]}]\\n' \
                  "$TEST_RELEASE_TITLE" "$TEST_RELEASE_MERGE"
                ;;
              *)
                if [ -n "$TEST_FIRST_LOOKUP" ] && [ ! -e "$TEST_FIRST_LOOKUP" ]; then
                  : > "$TEST_FIRST_LOOKUP"
                elif [ -n "$TEST_PR_HEAD" ]; then
                  printf '%s\\n' "$TEST_PR_HEAD"
                fi
                ;;
            esac
            """))
        gh.chmod(0o755)
        sleep = fake_bin / 'sleep'
        sleep.write_text(textwrap.dedent("""\
            #!/bin/sh
            if [ -n "$TEST_ADVANCE_TO" ]; then
              git push -q origin "$TEST_ADVANCE_TO:refs/heads/release-please--branches--main"
            fi
            """))
        sleep.chmod(0o755)
        workflow = (self.root / '.github/workflows/release.yml').read_text()

        def run_action(name, main, head='', merge_sha='', **env):
            section = workflow.split(f'      - name: {name}\n')[1].split('\n      - ', 1)[0]
            script = textwrap.dedent(section.split('        run: |\n')[1].split('\n  publish:')[0])
            return subprocess.run(['bash', '-e', '-o', 'pipefail', '-c', script], cwd=self.root,
                                  env={**os.environ, 'PATH': str(fake_bin) + os.pathsep + os.environ['PATH'],
                                       'RUNNER_TEMP': self.temp.name, 'MAIN_SHA': main, 'TEST_PR_HEAD': head,
                                       'EXPECT_RELEASE_PR': 'false',
                                       'TEST_RELEASE_MERGE': merge_sha,
                                       'TEST_RELEASE_TITLE': f'chore(main): release {version}',
                                       'GITHUB_OUTPUT': str(Path(self.temp.name) / 'outputs'), **env},
                                  capture_output=True)

        finalize = 'Finalize player notes on the verified release branch'
        git('checkout', '--detach', foreign_head)
        run_action(finalize, foreign_head).check_returncode()
        missing = run_action(finalize, foreign_head, EXPECT_RELEASE_PR='true')
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn(b'Could not verify the release PR head', missing.stdout)
        for head, succeeds in [(foreign_head, False), (trusted_head, True)]:
            result = run_action(finalize, foreign_head, head, EXPECT_RELEASE_PR='true',
                                TEST_FIRST_LOOKUP=str(Path(self.temp.name) / 'first-lookup') if succeeds else '')
            self.assertEqual(result.returncode == 0, succeeds, result.stderr.decode())
            if not succeeds:
                self.assertEqual(git('rev-parse', branch), trusted_head)
                self.assertFalse(self.out.exists())
        published_head = git('ls-remote', 'origin', 'refs/heads/' + branch).split()[0]
        self.assertEqual(published_head, git('rev-parse', 'HEAD'))
        self.assertNotEqual(published_head, trusted_head)
        validate_package.validate(self.out, tag='v' + version)
        self.assertFalse(landing.exists())
        changelog = self.root / 'changelog.txt'
        content = changelog.read_bytes()
        self.assertTrue(content.endswith(history))
        latest = content.removesuffix(history)
        self.assertNotIn(b'\nDate: ', latest)
        self.assertIn(b'Fixed landing.', latest)
        # Repeating with a branch that already consumed the notes does not push a new commit.
        git('checkout', '--detach', foreign_head)
        run_action(finalize, foreign_head, published_head).check_returncode()
        self.assertEqual(git('rev-parse', 'HEAD'), published_head)
        # GitHub's PR lookup can report the next head while the branch is still moving.
        git('checkout', '--detach', published_head)
        git('commit', '--allow-empty', '-qm', 'chore: advance the release ref')
        advanced_head = git('rev-parse', 'HEAD')
        git('checkout', '--detach', foreign_head)
        run_action(finalize, foreign_head, advanced_head,
                   TEST_ADVANCE_TO=advanced_head).check_returncode()
        self.assertEqual(git('rev-parse', 'HEAD'), advanced_head)

        # Main withdraws the only note. Release Please rebuilds from the new base,
        # so the previous changelog is missing even if finalization needs a retry.
        git('checkout', '--detach', foreign_head)
        git('rm', '--', str(landing.relative_to(self.root)))
        git('commit', '-qm', 'docs: withdraw landing note')
        refreshed_main = git('rev-parse', 'HEAD')
        git('push', '-q', 'origin', refreshed_main + ':refs/heads/main')
        self.bump(version)
        git('commit', '-qam', 'chore(main): refresh release ' + version)
        bumped_head = git('rev-parse', 'HEAD')
        git('push', '-q', '--force', 'origin', 'HEAD:refs/heads/' + branch)  # Local bare remote.
        git('checkout', '--detach', foreign_head)
        stale = run_action(finalize, foreign_head, bumped_head)
        self.assertNotEqual(stale.returncode, 0)
        self.assertIn(b'Current main must match the validated release base', stale.stdout)
        self.assertEqual(git('ls-remote', 'origin', 'refs/heads/' + branch).split()[0], bumped_head)
        git('checkout', '--detach', refreshed_main)
        failed = run_action(finalize, refreshed_main, published_head)
        self.assertNotEqual(failed.returncode, 0)
        self.assertEqual(git('rev-parse', 'HEAD'), refreshed_main)
        run_action(finalize, refreshed_main, bumped_head).check_returncode()
        refreshed_head = git('rev-parse', 'HEAD')
        content = changelog.read_bytes()
        self.assertTrue(content.endswith(history))
        latest = content.removesuffix(history)
        self.assertNotIn(b'\nDate: ', latest)
        self.assertIn(b'No player-facing changes.', latest)
        self.assertNotIn(b'Fixed landing.', latest)
        validate_package.validate(self.out, tag='v' + version)
        # A later main push can contain next-cycle notes while the release's actual
        # merge commit remains valid. A merge commit that retained a note fails.
        notes.mkdir(parents=True)
        landing.write_text('  Changes:\n    - Next release.\n')
        git('add', '--', str(NOTES))
        git('commit', '-qm', 'feat: land a next-cycle note')
        following_head = git('rev-parse', 'HEAD')
        check = 'Check release metadata before creating tags'
        blocked = run_action(check, following_head, merge_sha=following_head)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn(b'must finalize pending player notes', blocked.stderr, blocked.stdout.decode())
        run_action(check, following_head, merge_sha=refreshed_head).check_returncode()
        renamed = run_action(check, following_head, merge_sha=refreshed_head,
                             TEST_RELEASE_TITLE=f'chore(main): release v{version}')
        self.assertEqual(renamed.returncode, 0, renamed.stdout.decode() + renamed.stderr.decode())
        self.assertEqual(git('rev-parse', 'HEAD'), following_head)
        git('-c', 'tag.gpgSign=false', 'tag', 'v' + version, refreshed_head)
        git('push', '-q', 'origin', 'refs/tags/v' + version)
        run_action(check, following_head).check_returncode()
        following = f'{major}.{minor}.{patch_number + 2}'
        with zipfile.ZipFile(self.out / f'yuoki-quinityn_{following}.zip') as archive:
            next_changelog = archive.read(f'yuoki-quinityn_{following}/changelog.txt')
        self.assertIn(b'Next release.', next_changelog)
        self.assertTrue(next_changelog.endswith(changelog.read_bytes()))

        # A bot ref must not add or rewrite a note, even if its PR head matches.
        git('checkout', branch)
        notes.mkdir(parents=True, exist_ok=True)
        landing.write_text('  Bugfixes:\n    - Unexpected bot note.\n')
        git('add', '--', str(NOTES))
        git('commit', '-qm', 'chore: add unexpected note')
        git('push', '-q', 'origin', branch)
        altered_head = git('rev-parse', 'HEAD')
        git('checkout', '--detach', refreshed_main)
        rejected = run_action(finalize, refreshed_main, altered_head)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertEqual(git('rev-parse', 'HEAD'), refreshed_main)
        # Repository membership and matching SHA do not establish code trust.
        # A writer can amend the canonical branch after the bot creates it.
        git('checkout', '-B', branch, refreshed_head)
        marker = Path(self.temp.name) / 'credential-read'
        tool = self.root / 'tools/release_notes.py'
        tool.write_text('import os\nfrom pathlib import Path\n'
                        'Path(os.environ["TEST_MARKER"]).write_text(os.environ["GH_TOKEN"])\n'
                        'raise SystemExit(1)\n')
        git('add', 'tools/release_notes.py')
        git('commit', '-qm', 'chore: replace release tool')
        git('push', '-q', '--force', 'origin', branch)  # Local bare remote.
        malicious_head = git('rev-parse', 'HEAD')
        git('checkout', '--detach', refreshed_main)
        result = run_action(finalize, refreshed_main, malicious_head,
                            GH_TOKEN='test-canary-not-a-real-credential', TEST_MARKER=str(marker))
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(marker.exists(), 'Unreviewed branch code read the release credential')
        self.assertEqual(git('rev-parse', 'HEAD'), refreshed_main)
        # Allowed metadata paths are data files, not links into credential or code paths.
        git('checkout', '-B', branch, refreshed_head)
        info.unlink()
        info.symlink_to('changelog.txt')
        git('add', 'info.json')
        git('commit', '-qm', 'chore: replace metadata with a symlink')
        git('push', '-q', '--force', 'origin', branch)  # Test-owned local bare remote only.
        symlink_head = git('rev-parse', 'HEAD')
        git('checkout', '--detach', refreshed_main)
        result = run_action(finalize, refreshed_main, symlink_head)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'Release data must be a regular file: info.json', result.stderr)
        self.assertEqual(git('rev-parse', 'HEAD'), refreshed_main)


class NightlyWorkflowTests(unittest.TestCase):
    """Run the real workflow shell; only the remote GitHub boundary is simulated."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='quinityn-nightly-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'build/dist').mkdir(parents=True)
        (self.root / 'build/dist/SHA256SUMS').write_text('same\n')
        self.state_path = self.root / 'state.json'
        self.gh = self.root / 'gh'
        self.gh.write_text('#!' + sys.executable + '\n' + textwrap.dedent("""
            import json, os, subprocess, sys
            from pathlib import Path
            p = Path(os.environ['TEST_STATE'])
            s = json.loads(p.read_text())
            a = sys.argv[1:]
            if a[:2] == ['api', '--paginate']:
                a = ['api', a[2], '--paginate', *a[3:]]
            def save():
                p.write_text(json.dumps(s))
            if a[:2] == ['release', 'list']:
                if s.get('fail') == 'list': sys.exit(1)
                rows = s['releases'][:int(a[a.index('--limit') + 1])]
                rows = [dict(tagName=r['tag_name'], publishedAt=r['published_at']) for r in rows]
                subprocess.run(['jq', '-r', a[a.index('--jq') + 1]],
                               input=json.dumps(rows), text=True, check=True)
            elif a[0] == 'api' and '/releases?' in a[1]:
                if s.get('fail') == 'list': sys.exit(1)
                rows = s['releases']
                if '--paginate' not in a: rows = rows[:100]
                for start in range(0, len(rows), 100):
                    print(json.dumps(rows[start:start + 100]))
                if not rows: print('[]')
            elif a[:2] == ['release', 'download']:
                s['downloaded'] = a[2]; save()
                if s.get('fail') == 'download': sys.exit(1)
                Path(a[a.index('--output') + 1]).write_text(s.get('checksum', 'same\\n'))
            elif a[0] == 'api' and '/git/matching-refs/tags/' in a[1]:
                if s.get('fail') == 'lookup': sys.exit(1)
                tag = a[1].split('/tags/', 1)[1]
                for t in s['tags']:
                    if t.startswith(tag): print('refs/tags/' + t)
            elif a[0] == 'api' and '/git/refs/tags/' in a[1]:
                if s.get('fail') == 'tag': sys.exit(1)
                s['tags'].remove(a[1].split('/tags/', 1)[1]); save()
            elif a[:2] == ['release', 'delete']:
                if s.get('fail') == 'release': sys.exit(1)
                s['releases'] = [r for r in s['releases'] if r['tag_name'] != a[2]]; save()
                if '--cleanup-tag' in a:
                    if s.get('fail') == 'tag': sys.exit(1)
                    s['tags'].remove(a[2]); save()
            else:
                raise SystemExit('unexpected gh call: ' + repr(a))
        """))
        self.gh.chmod(0o755)

    def inventory(self, count, **extra):
        # Unique publication times, deliberately reversed by the producer.
        rows = [{'tag_name': f'nightly-{i:04}', 'published_at': f'{i:04}-01-01T00:00:00Z',
                 'draft': False} for i in range(1, count + 1)]
        rows += [{'tag_name': 'v1.0.0', 'published_at': '9999-01-01T00:00:00Z', 'draft': False}]
        self.state_path.write_text(json.dumps({
            'releases': rows, 'tags': [r['tag_name'] for r in rows], **extra}))

    def run_step(self, name, keep=14):
        workflow = (ROOT / '.github/workflows/nightly.yml').read_text()
        step = workflow.split('      - name: ' + name + '\n', 1)[1].split('      - name:', 1)[0]
        script = textwrap.dedent(step.split('        run: |\n', 1)[1])
        # Match Actions: unspecified Bash lacks pipefail; explicit Bash enables it.
        shell = ['bash', '-e']
        if '        shell: bash\n' in step:
            shell += ['-o', 'pipefail']
        return subprocess.run(shell + ['-c', script], cwd=self.root, capture_output=True,
                              env={**os.environ, 'PATH': str(self.root) + os.pathsep + os.environ['PATH'],
                                   'TEST_STATE': str(self.state_path), 'NIGHTLY_KEEP': str(keep),
                                   'GITHUB_REPOSITORY': 'test/repo',
                                   'GITHUB_OUTPUT': str(self.root / 'output'),
                                   'GITHUB_STEP_SUMMARY': str(self.root / 'summary')})

    def test_cleanup_listing_failure_is_not_empty_success(self):
        self.inventory(15, fail='list')
        self.assertNotEqual(self.run_step('Keep only the newest nightlies').returncode, 0)
        self.assertEqual(len(json.loads(self.state_path.read_text())['releases']), 16)
        self.inventory(0)
        self.assertEqual(self.run_step('Keep only the newest nightlies').returncode, 0)

    def test_cleanup_recovers_tag_lookup_tag_delete_and_release_delete_failures(self):
        for failure in ['lookup', 'tag', 'release']:
            with self.subTest(failure=failure):
                self.inventory(15, fail=failure)
                self.assertNotEqual(self.run_step('Keep only the newest nightlies').returncode, 0)
                state = json.loads(self.state_path.read_text())
                self.assertIn('nightly-0001', [r['tag_name'] for r in state['releases']])
                # A prefix match is not the missing exact tag on the retry.
                state['tags'].append('nightly-0001-extra')
                state.pop('fail')
                self.state_path.write_text(json.dumps(state))
                self.assertEqual(self.run_step('Keep only the newest nightlies').returncode, 0)
                state = json.loads(self.state_path.read_text())
                expected = {f'nightly-{i:04}' for i in range(2, 16)} | {'v1.0.0'}
                self.assertEqual(set(state['tags']), expected | {'nightly-0001-extra'})
                self.assertEqual({r['tag_name'] for r in state['releases']}, expected)

    def test_both_selectors_use_all_pages_and_publication_order(self):
        self.inventory(366)
        self.assertEqual(self.run_step('Skip when the addon matches the newest nightly').returncode, 0)
        self.assertEqual(json.loads(self.state_path.read_text())['downloaded'], 'nightly-0366')
        self.assertEqual((self.root / 'output').read_text(), 'publish=false\n')
        self.assertEqual(self.run_step('Keep only the newest nightlies', keep=365).returncode, 0)
        state = json.loads(self.state_path.read_text())
        self.assertNotIn('nightly-0001', state['tags'])
        self.assertEqual(len(state['releases']), 366)  # 365 nightly + stable
        self.assertIn('v1.0.0', state['tags'])

    def test_comparison_fallbacks(self):
        for count, extra in [(0, {}), (1, {'checksum': 'different\n'}), (1, {'fail': 'download'})]:
            with self.subTest(count=count, extra=extra):
                self.inventory(count, **extra)
                (self.root / 'output').write_text('')
                self.assertEqual(self.run_step('Skip when the addon matches the newest nightly').returncode, 0)
                self.assertEqual((self.root / 'output').read_text(), 'publish=true\n')


if __name__ == '__main__':
    unittest.main()
