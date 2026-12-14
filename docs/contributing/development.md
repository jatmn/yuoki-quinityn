# Development and installation

[Documentation index](../README.md)

## Install a development preview

For player installation, required versions and existing saves, start with
[Getting started](../guides/getting-started.md). The steps below reproduce the
source baseline and build the mod from this repository. Run commands from the
repository root.

## Exact dependency revisions

These immutable source revisions remain the recorded engine-test baseline.
They are not a claim that the published Mod Portal ZIPs were tested byte for
byte. Both dependencies are released; their former development branches are
not installation prerequisites.

| Dependency | Commit | Purpose |
| --- | --- | --- |
| Yuoki 1.3.3 | `2234cf1880bbd84be9a51d14c1f0f8b1e313532b` | Reproducible source tests/builds; includes `yi.lib.recipe.atomics.make_recipe` |
| yi_engines 1.3.2 | `7a75da571fa73431f355ca77e5af94e030a1bb7d` | Reproducible source tests/builds |
| Factorio + Space Age | 2.1.24, build 87808 | Official headless Linux archive |

Prepare dependency source checkouts using Python 3 and Git:

```sh
python3 tools/prepare_dependencies.py
```

The script creates isolated checkouts under `build/dependencies`, verifies their exact revisions, and refuses to overwrite a different or modified checkout. It does not patch source, edit an installed game, or change upstream branches.

Both pins are tagged releases that supply the recipe and fluid names used by
Quinityn's research unlocks. They also include the
Factorio 2.1.24 compatibility fixes, Yuoki's adjustable-inserter cleanup setting
and the recipe-less Cimota direction that the primitive Cimota upgrade relies on.
Yuoki also includes the one-way atomics recipe builder (`make_recipe`) used by
the Primitive Cimota conversions. If an
older pin is already prepared, pass `--directory` with a new empty directory
and use it for the test/package `--dependencies` argument.
The published preview still bundles the older Yuoki source build; it does not
track later source or Mod Portal releases.

Get the official test engine from [Factorio's 2.1.24 headless download](https://factorio.com/get-download/2.1.24/headless/linux64). Extract it to a development directory. This repository does not redistribute the game.

## Run the checks

```sh
python3 tools/test.py \
  --factorio /absolute/path/to/factorio/bin/x64/factorio \
  --dependencies build/dependencies
```

The runner creates isolated mod links and an isolated game write directory inside `build/test`. Engine invocations are sequential. It checks actual loading, that the engine uses every field of prototypes whose names start with `quinityn` (`--check-unused-prototype-data`), prototype contracts, zero-inventory resource/technology closure, finite starting-stock cost, terrain on three seeds, native walking routes across 20 seed/setting combinations, independent generation controls, native crafting milestones, ordinary-rock isolation on all planets, Quinityn flyash discovery, unfiltered/filtered Fatmice operation, alternate rocket fuel and runtime fixtures. It saves logs and temporary test maps under `build/test`.

The test harness is a separate test-only mod. It never ships in the playable zip. Native fixtures inject ingredients and power to isolate machinery, research and rocket behavior; the separate dependency and budget checks verify where the materials come from. Player landing uses a narrow facade because the headless API cannot create a LuaPlayer. These distinctions are recorded in [validation](validation.md).

For Transport Drones compatibility, prepare an unmodified checkout of
[`Klonan/Transport_Drones`](https://github.com/Klonan/Transport_Drones) at
`c5d0ce2b1238d7f13373826979539d002be1168f` (2.1.4), then add
`--transport-drones /absolute/path/to/Transport_Drones` to the command above.
The focused check can also run via `tools/test_transport_drones.py` with the
same engine, dependency and Transport Drones arguments. It compares every
generated helper field against a control with Quinityn's final rewrite absent,
retaining its local items in both loads. It checks zero Quinityn helper unlocks,
native selection, requester/buffer item and fluid delivery before Trade/Engines,
and reloads a save with reconstructed legacy helper gates. Both default fuel and
Yuoki hydrogen fuel settings are covered. Roads, drones and stock are injected;
this is headless integration evidence, not a graphical or progression playthrough.
Each focused invocation creates and prints a unique directory under `--output`
(default `build/transport-drones`), retaining logs and saves there. Repeated or
concurrent focused runs use separate files, including legacy-save fixtures.

For Mining Drones compatibility, prepare an unmodified checkout of
[`Klonan/Mining_Drones`](https://github.com/Klonan/Mining_Drones) at
`fe827d2aac19132875581db703f5850bcc2b17dd` (2.1.1), then add
`--mining-drones /absolute/path/to/Mining_Drones` to the full test command.
The focused `tools/test_mining_drones.py` accepts the same engine, dependency
and Mining Drones arguments. It compares every generated selector and unlock
with a Yuoki/Engines/Mining Drones control, checks native selection and actual
Durotal/Nuatreel mining before refining, and reloads a save with reconstructed
direct and hidden bridge gates. Depots, drones and reachable ore are injected.
These headless fixtures leave graphical-client validation separate. Each run
retains its logs and saves in a unique directory under `--output`.

For the optional Milestones preset addon, prepare an unmodified checkout of
[`Wiwiweb/FactorioMilestones`](https://github.com/Wiwiweb/FactorioMilestones) at
`87bcc2088aafeaa2166e72c1944e06fcb19f832f` (1.5.3), then add
`--milestones /absolute/path/to/FactorioMilestones` to the full test command.
New games with and without the test harness must log that Milestones
auto-detected the Space Age preset and loaded the Quinityn addon without
validation errors. The harness also checks that every tracked item exists and
every kill entry is a Quinityn enemy, not a Nauvis biter or Gleba stomper.
Milestones only tracks forces with players, which the headless engine cannot
create. Crediting the entries, starting equipment and the preset reset on an
existing save need a graphical client.

The enemy fixture uses flat arenas on Nauvis and Quinityn to check native nest
offspring, the engine's colony-building command and laser damage for all enemy
sizes. It also fires capture rockets using normal enemy targeting at both native
and Uni-touched nests on Quinityn, checking ammunition use and captive ownership.
Natural generation and planet isolation remain covered by map-control
samples. This does not simulate the autonomous expansion timer or render sprites.

The Stomp-a-tron fixture checks native nest spawning at 0%, 45%, 80% and 100%
evolution, both nest types, actual death loot and laser damage. Quinityn nests
are also deliberately placed on all five other built-in planets to exercise
the off-planet spawn guard. Prototype checks cover the full evolution curves,
half-size body/leg geometry and referenced attack/death effects, including the
absence of wrigglers, mineable egg shells and Gleba nest construction. These
flat-arena fixtures do not establish graphical fidelity or combat balance.

The primitive Cimota upgrade fixture places primitive machines running the
water recipe and a stone conversion beside existing pipes on a flat Nauvis
arena. It marks them with a blank and a configured upgrade planner and with an
edited blueprint of the layout, lets construction robots replace them, and
hand-replaces another through a character. It checks the position and
orientation, kept pipes, the pipe connection after choosing a full Cimota fluid
recipe without rotating, returned machines, burner fuel and stranded
ingredients. The headless API marks blueprint upgrades only in super-forced
build mode, and the blueprint is edited directly rather than through the upgrade
planner GUI. Robots, stock and power are injected; no graphical client is
involved.

The inserter fixture uses Yuoki's real `yuoki-inserter-cleanup` setting and all
eight affected recipes. A detection-only `bobinserters` stub activates the
setting; it does not simulate recipe visibility or prove Bob's adjustment UI.
Checks cover cleanup off/on, saved-game toggles in both directions and removal
of the supported mod, for researched and unresearched forces. Ordinary inserters,
recycling unlocks, completed research and unrelated recipe state are preserved.

## Build installable zips

```sh
python3 tools/package.py --dependencies build/dependencies
```

This produces the addon, Yuoki and Engines ZIPs plus `SHA256SUMS` under
`build/dist`. ZIP timestamps and ordering are deterministic. The addon ZIP
includes `LICENSE`, `NOTICE`, artwork provenance, the mod thumbnail and in-game
graphics. Tests, tooling, research docs, contributor and agent instructions,
GitHub configuration, build output and the full-resolution README landscape
(`graphics/quinityn-landscape.png`) are excluded. Both dependency packages
retain their source, graphics and upstream license files. See
[CONTRIBUTING.md](../../CONTRIBUTING.md) for change-specific validation and the
[release guide](../maintainers/releases.md#publication-checks) for publication checks.

For the addon alone:

```sh
python3 tools/package.py
```

Ordinary development keeps the last stable source version. Add player-facing
notes in a new file under `changelog/unreleased/`. The release workflow assigns
version and date headers. Development packages combine pending notes into a
numeric upcoming-patch section without changing tracked source files.
See the [release guide](../maintainers/releases.md) for the version policy,
credentials, publication and retries. The historical
`v0.1.0-preview.2` tag and its 0.1.0 mod ZIP remain unchanged.

## Lightweight CI

CI runs on pull requests and pushes to `main`. One small `changes` job reads the
complete Git diff, then invokes only the affected reusable validation workflows.
This avoids GitHub's capped file list for event-level path filters. Unrelated
validation jobs do not start runners. Documentation PRs pay only for change
detection, except edits to `docs/guides/progression.md`,
`docs/contributing/validation.md`, `docs/test-results.txt`, or `docs/README.md`,
which also run Python validation. When
updating the chapter count, keep the number between
`<!-- guide-chapter-count -->` and `<!-- /guide-chapter-count -->` in both
documents equal to the count asserted in `tests/prototypes.py`.
Edits to `prototypes/sprite_layer.lua` or its callers
`prototypes/production.lua`, `prototypes/enemies.lua`, and
`prototypes/stomp-a-trons.lua` also run that Python job. Graphics walks call
`sprite_layer(value)`. Requiring `width` or `size` as well leaves filename-only
layers untinted. Only the enemy walk may call `sprite_layer(value, true)`,
because it also meets sounds. That Python job installs Lua 5.2 and runs the
Cimota, stomp, and enemy walks, so a width-or-size check written after
`sprite_layer(value)` still fails.
Topic branch pushes do not trigger duplicate runs, and a new update cancels the
superseded CI run for that PR; each push to `main` has its own concurrency group,
so a later documentation-only push cannot cancel an earlier push's full Lua checks.
The router is loaded from the comparison revision, so a PR that edits it cannot
disable its own validation. A final `CI result` job always runs and fails if any
selected check failed or was cancelled; it is the stable check name to require in
branch rules. No CI job downloads or runs Factorio, Space Age, Yuoki or Engines;
engine validation remains local. This CI matches the other Yuoki mod repositories.

| Changed surface | Checks that run |
| --- | --- |
| Runtime Lua | Lua syntax, Luacheck, StyLua; addon packaging |
| Test-only Lua | Lua checks only |
| Python outside packaging tools, or `.ruff.toml` | Python syntax, Ruff lint and CI/release regressions; no game tests execute |
| `tools/package.py` or `tools/validate_package.py` | Python syntax, Ruff lint, regressions and packaging |
| `info.json`, locale, graphics, other shipped files | Metadata and package validation |
| `changelog/unreleased/*.txt` | Player-note format and development package validation |
| `.luacheckrc` or `.stylua.toml` | Lua checks on every tracked Lua file |
| One validation workflow file | actionlint plus the workflow being changed |
| Dispatcher (`ci.yml`) or `tools/ci_changes.py` | All four validation workflows |
| Release configuration/version records or release workflows | Python release tests and package validation; actionlint for workflows |
| `docs/guides/progression.md`, `docs/contributing/validation.md` | Python validation, including the guide chapter count regression |
| `docs/test-results.txt`, `docs/README.md` | Python validation that the engine log stays an archived snapshot |
| `prototypes/sprite_layer.lua`, `prototypes/production.lua`, `prototypes/enemies.lua`, `prototypes/stomp-a-trons.lua` | Lua checks, packaging, and the sprite-layer regression |
| Other files under `docs/`, `AGENTS.md`, `CONTRIBUTING.md` | Change detection only |

The README, changelog, license files and `graphics/README.md` ship in the addon,
so changes to them trigger packaging. A mixed change runs the union of its
affected checks. The router disables rename detection so both the old and new
paths are considered; deletions also select their affected checks. An unavailable
comparison revision fails the routing job instead of silently skipping validation.
On pull requests, Lua syntax, lint and formatting check only added, modified or
renamed Lua files, including changes between regular files and symlinks; deleted
files are excluded. The exception is PRs that change `.luacheckrc`, `.stylua.toml` or
`.github/workflows/lua.yml`: they check all tracked Lua files, so lint, formatter or
tool-version changes are validated against the baseline before merge. After merge,
a push to `main` checks all tracked Lua files when the Lua surface changes. Configuration is parsed even when a PR changes no Lua
files. The one-time repository-wide formatting baseline from
[issue #9](https://github.com/jatmn/yuoki-quinityn/issues/9) is complete; ordinary
PRs should leave unrelated Lua files untouched.

The Lua workflow uses Lua 5.2 syntax, Luacheck 1.2.0 and StyLua 2.5.2, as separate
**Lua / Luacheck** (syntax and lint) and **Lua / StyLua** (formatting) checks. Factorio
data/runtime globals are declared separately in `.luacheckrc`; line length is
left to StyLua. The intentional empty heavy-oil opt-out in `data-final-fixes.lua`
retains a file-local exemption; its unused bridge-loop index now uses `_` and
needs no exemption.

Run the same checks locally from the repository root:

```sh
# Replace these paths with the Lua files you changed. Format before checking.
luac5.2 -p .luacheckrc
luac5.2 -p control.lua
luacheck control.lua
stylua --config-path .stylua.toml control.lua
stylua --check --config-path .stylua.toml control.lua
git ls-files -z -- '*.py' | xargs -0 -r ruff check --config .ruff.toml --
actionlint
python3 tools/package.py
python3 tools/validate_package.py
```

For the full Lua baseline check used after merge:

```sh
git ls-files -z '*.lua' | xargs -0 -r -n1 luac5.2 -p
git ls-files -z '*.lua' | xargs -0 -r luacheck --
git ls-files -z '*.lua' | xargs -0 -r stylua --check --config-path .stylua.toml --
```

The Python syntax step parses tracked `.py` files without importing or running them.
Ruff 0.17.3 then lints them with the shared correctness-only `.ruff.toml` (E9 syntax
errors and Pyflakes: undefined names, unused imports/variables; no style rules). Package
validation checks metadata, the versioned ZIP root, every tracked release file
and its bytes, required entrypoints/notices, developer-file exclusions and the
SHA256 checksum. It also validates Factorio changelog formatting and matching
version records. Python CI runs `python3 tools/test_releases.py` for release
packages and simulated portal upload responses. The addon ZIP/checksum is
attached to its validation workflow run for seven days. The Release workflow
handles stable publication. These checks do not prove game API usage,
recipe correctness, graphics rendering or gameplay.

Python CI runs `python3 tests/localization.py` and
`python3 tests/localization.py --canary`. Every locale file must match the
English section keys and `__N__` placeholders, and the canary must fail after
a key, a placeholder, or a locale file is removed from the tree or in a
commit. The same job runs
`python3 tools/test_ci_changes.py`, a standard-library CI regression suite.
It checks surface isolation and the real Git-to-router path with 3,500
documentation files followed by a Lua change, plus cross-surface
renames, deletions, unusual filenames and an invalid comparison revision.
It also proves that an edited router cannot disable its own checks, that
configuration-only PRs select every Lua file, and that the file-selection step
shared by the Luacheck and StyLua jobs stays identical. Lua CI runs the focused
file-selection and compiler cases, including filenames beginning with `-`.

## Source layout

- `prototypes/planet.lua`: planet, navigation route, wasteland terrain, unicomp sea and generation controls.
- `prototypes/production.lua`: bootstrap, science, foundations and orbital recipes.
- `prototypes/technology.lua`: finite and infinite research.
- `prototypes/research-tiers.lua`: explicit production upgrades, their prerequisites, representative icons and recipe assignments.
- `prototypes/recipe-stages.lua`: upstream recipe ownership and progression families.
- `data-final-fixes.lua`: final visit gates, preservation of prior unlock requirements and foundation compatibility.
- `scripts/progression.lua`: physical arrival, research bridges, configuration reconciliation and limited starter patches.
- `prototypes/tips.lua` and `locale/en/quinityn.cfg`: native in-game progression guide.
- `tests/`: engine-backed contract tests and bootstrap analysis.
- `docs/lore/research.md`: historical sources, lore and adaptation boundaries.

The addon references installed dependency/Space Age art rather than copying it. Planet/world graphics reuse and tint existing assets. Original salvage and science icons are included under `graphics/icons`; their prompts and references are recorded in [graphics/README.md](../../graphics/README.md).

Keep Quinityn's English, German, Polish, Russian and Simplified Chinese locale
files in sync. Preserve Factorio placeholders and rich text links in each translation.
`tests/localization.py` enforces the same sections, keys and `__N__`
placeholders for every top-level locale cfg in the index or on the base
revision, and fails if one of those files is removed.
Yuoki and Engines supply the names of their own recipes and fluids.
