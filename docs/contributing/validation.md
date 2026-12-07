# Validation record — 0.1.0 development

[Documentation index](../README.md)

The earlier development checks used official Factorio **2.1.21 + Space Age** and the pinned, unmodified Yuoki/Engines 1.3.0 source revisions listed in [development](development.md#exact-dependency-revisions). The Cimota progression checks below use **2.1.23 + Space Age** with those same pins. Both dependencies now have released Mod Portal versions; this record describes the pinned source tests, not a new validation run against the published ZIPs. The [earlier development snapshot validation record](https://github.com/jatmn/yuoki-quinityn/blob/v0.1.0/docs/validation.md) remains available for the earlier preview.

## Factorio 2.1.24 compliance — 2026-10-31

The complete `tools/test.py` suite, including `--transport-drones` (2.1.4),
passes with official headless **2.1.24 build 87808** and the Yuoki/Engines
**1.3.1** pins, which are now also the declared minimum versions in
`info.json`. Before this change, `tools/prepare_dependencies.py` could not prepare
a fresh checkout: the previous Engines pin `dd13f42` belongs to no branch.

The 2.1.22–2.1.24 API changes Quinityn uses (fluid-filter return type and
`on_player_respawned` data) were already handled. Factorio's
`--check-unused-prototype-data` reported 60 ignored fields in Quinityn's own
prototypes: stale `icon` values beside tinted `icons`, the planet's
`water`/`starting_area` keys (never part of 2.x planet generation settings),
and Yuoki's Factorio 1.x fluid-box sizing copied onto the burner separator.
They are removed, and the load step now fails if any return. A data dump
comparison shows only those fields changed. The Nauvis–Quinityn route icon is
now explicit because Space Age generates it from `planet.icon`, and it is
identical to before.

The remaining unused-field warnings come from the dependencies: 842 from
Yuoki 1.3.1 and 576 from Engines 1.3.1. These include three `group` fields on
the Engines air-filter recipes, which appear because Quinityn enables the
Fatmice filter mode. Vanilla 2.1.24 data reports none. These are headless
checks; no graphical client was run for this change.

## Cimota progression — 2026-10-24

The native prototype regression fails against the original 39-unlock Cimota
bundle and passes with 13 core unlocks, three local conversion tiers, two
planetary tiers and the Krakon repair tool moved to Maintenance. Native force,
research and character fixtures cover discovery-only, remote-view,
characterless, other-force, delayed-discovery and independent planetary gates,
plus save reload. Headless player fields use the existing narrow facade.

An actual configuration upgrade from the old effect assignments preserves
completed Cimota research, 37.5% pending research, a built machine, its stored
inputs and existing calcite stock. The saved calcite recipe does not craft
while locked; the same machine resumes after its new branch is researched.
The closure and constructive budget include the later mineral tier needed
for renewable local ores. Calcite requires a Vulcanus landing even if Advanced
asteroid processing is researched.

A graphical client checked the first-tier research effects, planetary
prerequisites, actual LuaPlayer remote viewing of Vulcanus and physical arrivals
on both planets, and conversion-research tip notifications. All five added tips
rendered their descriptions and native crafting animations; the Fulgora scene
completed a loop. The Vulcanus research/remote/landing/tip sequence was repeated
with **Transport Drones 2.1.4**. Both planetary gate fixtures also passed their
headless create/reload checks with that mod. Depot-request ownership remains
the separate issue #62.

These fixtures supply earlier research, transport the test character and
inject demonstration inputs. They verify gates, migration and rendering,
not a continuous landing-to-rocket playthrough or measured balance. This run
does not revalidate the issue's original Factorio 2.1.21 build.

## Feedback checks

| Requested behavior | Evidence |
| --- | --- |
| Larger, irregular, seed-varied starter ore | Actual engine generation on seeds 1, 42 and 8675309: each patch contains 135k–149k ore, has at least 180 tiles, and its centroid changes with the seed. Targets are 125k–150k per patch. |
| Natural coastlines without the artificial pond | The fixed pond expression is removed. Origin and the former inlet remain dry; runtime pumping finds an actual natural shoreline. |
| Smaller but mostly connected land | Warped ridged noise and a continuous winding land connection join the landing district to the surrounding world. In three 720×720-tile samples, land occupies 32–62% of the sample; 92–100% of sampled land connects to the starting district. Connectivity is measured on a 2-tile sampling grid. |
| Dense, sparse stockpile districts and starter salvage | Three samples verify dense clusters in fewer than half of the sampled 64-tile districts, with at least 15 stockpiles within 160 tiles of the start and at least 30 beyond it. Starter clusters replace the previous uniformly rare placement. The shared placement probability is 0.06, tuned down to keep the landscape from filling with wrecks. |
| More cosmetic terrain | Nine generated tile types include weathered soil, dead turf and ash-covered earth. Three native samples contain 42.9%, 52.7% and 54.3% natural ground (including ashy margins) among their land tiles, retaining the original scarred terrain. In these samples, 100.0%, 97.2% and 95.7% of solid soil/turf land boundaries meet mixed ash/earth before reaching scarred ground. The regression requires at least 75%. Each of six new plant/stone decorative types must generate more than ten placements, all on old soil/turf or its ashy margin. The eleven decorative types include four decayed plants, two ordinary stone sizes, volcanic fragments, cracks, pumice and machinery debris. |
| Impassable unicomp | The engine rejects placement of small/medium/big/behemoth biters and a spitter on unicomp. Native pathfinding cannot leave an island through a unicomp moat. |
| Icons | Original RGBA salvage and bottle icons are packaged at 256×256. The updated bottle is inspected at 32px inventory size; the salvage was inspected at 64px. The bottle contains purple unicomp and a Technic Sign badge. [References and final prompts](../../graphics/README.md). |
| Planet-local rock discovery | Native character mining of big, huge and sand rocks on Nauvis, Vulcanus, Gleba, Fulgora, Aquilo and Quinityn returns ordinary drops, no ash and no science unlock. Native mining of a naturally generated Quinityn rock returns flyash and reveals science before factory research; the production-milestone fixture independently verifies discovery after factory manufacture. Actual map generation on every other built-in planet contains no Quinityn rock clones. Quinityn samples contain no ordinary mineable rocks; prototype checks retain all 36 native sprite variations on the tinted clones. |
| Fatmice and later filters | A real Fatmice produces ash unfiltered while the filter recipes remain locked. After the later research, a powered and fluid-fed machine stays idle without a clean filter, then consumes exactly one to capture a dirty filter; a real dirt washer returns one clean filter and six ash with no wastewater. Equal 60-tick working samples use machine-attributed native pollution statistics to verify twice the filtered removal, excluding natural absorption. Prototype checks verify the required filter, exact 2x emissions multiplier and higher filtered capture throughput. The startup option is replaced by research tiers. |
| Flyash rocket fuel | Real assemblers consume 750 ash to produce ten mixed fuel, then a chemical plant consumes those ten to produce one rocket fuel. Closure verifies both this route and the filter ingredients are locally available. These fixtures inject inputs and power; they are not a continuous factory playthrough. |
| Factory-only science | Only the three Yuoki factories receive the category; the character and vanilla assemblers do not. Each real factory refuses to start with only four ash, then consumes the fifth ash and manufactures five science packs; a vanilla assembler rejects the recipe. A paired fixture on the same three factories runs equal ingredient sets with and without productivity modules through one completed bonus cycle and checks the extra packs against the live productivity bonus. |
| Dedicated signs | All three factories produce exactly one Technic Sign from the specified expensive inputs, without byproducts. Recipe work is 30 seconds before machine speed. |
| Primitive Cimota | The machine uses Cimota graphics, retains the bootstrap ID/cost/180 kW/6 pollution/no modules, and runs at 0.5 crafting speed. A real fixture produces water burning raw F7 without grid power. F7 is 1 MJ versus wood's 2 MJ. |
| Unknown localization keys | All 298 Quinityn prototypes are audited against the installed English dictionaries, including explicit references, implicit visible names and surface-property units. Missing custom unit/category/route/generator labels are supplied. |
| Planet controls | N4/F7 control membership lists only Quinityn; native generation on all five other planets produces no Yuoki ores. Paired seed-42 samples cover 768×768 tiles and verify increasing liquid coverage, terrain scale, independent enemy settings, cliff disable and tree frequency/coverage/disable. Setting Nauvis enemy controls to zero leaves Quinityn nest positions identical. |
| Coastal cliffs and poisoned trees | A planet-local Fulgora cliff clone uses native tile collision to restrict placement to machinery-covered ruined districts, including in previews. Generated cliff origins are checked on paired controls and the 20 route cases. Native rotated end pieces can overhang neighboring tiles at district edges. A majority remain coastal, with some inland; the narrower habitat further reduces counts beyond the earlier half-density tuning. Both dead-tree variants retain lavender-tinted native sprites. Placement probability is reduced by 20%; the paired default sample contains 360 trees versus 445 at PR #1 head `2c7d5d3` (19.1% fewer). Doubling coverage increases them and disabling produces zero. See the sample counts in `test-results.txt`. |
| Landing access | Native behemoth-biter collision paths from both distant land exits and at least one naturally generated nest reach the landing point in each of 20 cases: eight default seeds and four seeds at liquid coverage 1/6, 6, and coverage 2 with frequency 6. Terrain/entities are never cleared for these checks. Cliffs, trees, rocks and wrecks leave the inner land connection clear. |
| Uni-touched enemies and habitat | Quinityn uses separate purple-tinted biters, spitters, worms and nests. All four sizes take 5% less native laser damage than their ordinary counterparts, retaining other resistances. The native fixture verifies nest offspring and colony construction via the engine's `build_base` command on Quinityn and Nauvis; it uses flat arenas, not a timed autonomous expansion simulation. Prototype checks retain evolution weights and size-specific build lists, and keep vanilla spawn/build references unchanged. Map-control samples check Uni-touched nests/worms on brown slag and no Uni-touched generation on other built-in planets. Quinityn colonies can still be placed on all eight walkable tile types. |
| Salvage path | A naturally generated stockpile mines into 20 salvage; the actual arrival handler unlocks a visible hand-sorting recipe. Its icon now matches the salvage input, and item/guide text links directly to the recipe. The original ingredient/output IDs and unlock remain intact. The Yuoki crushers y-crusher and y_crusher2 run the same recipe with the same outputs; iron, copper, carbon, stone and timber dressing stay hand-crafted. |
| Research progression | Survey requires discovery; native landing without discovery is rejected, discovery alone grants no recipes, and a discovered physical landing opens the survey. All pack-based Quinityn research consumes local science. Closure reaches the first packs before Power, local rockets, Y2 and existing Scientific Reputation byproducts. Exactly eight advanced module technologies, P3 and the research center wait for orbital science. Yuoki artillery shells also wait on vanilla artillery, which needs space science and Vulcanus metallurgic science; their own research still uses red, green, and Quinityn packs. Green transport tubes wait for the foundry, because their recipes use metallurgy; that research still uses red, green, and Quinityn packs. Requester and buffer chests wait on vanilla logistic-system, and the wider requester and buffer chests follow that requester research, so both stay outside the local closure. Quinityn space science waits on the vanilla space science pack and stays outside that closure. Apart from the space-gated or vanilla-gated research already listed in this row, every other finite Quinityn technology remains locally reachable, with `quinityn-foundry-melting`, `quinityn-asteroid-crushing`, both planetary field surveys and their Cimota conversion branches as the remaining named exceptions. Each directly space-gated research has all its other packs locally available. Yuoki power and infrastructure keeps only coal dust, coal briquettes, wooden briquettes, heat pipes, the emergency generator and `y_bg-1`. Industrial energy storage follows power, ore washing and advanced components, and it keeps the disposable batteries, capacitor blocks and the small accumulator. Compressed coal fuel, loaded mixed fuel, mud residue fuel, Durotal repair tools, the Stirling solar dish, the alien solar collector, the large accumulator, the flywheel buffer, the high-flow compensator, the medium, big and huge Generator-S machines, the high-capacity boiler, the high-pressure steam turbine and the electric water generator are separate researches. Advanced electric generation keeps only the small Generator-S. The high-flow compensator does not require Quantum materials or Quantum power systems, and the Quantum Composer requires the compensator. Industrial fluid and electric infrastructure follows Yuoki power and advanced components. It unlocks the Yuoki pipes, lamps, medium substation, signal pole and 15,000-unit tank. The 50,000-unit tank follows that infrastructure, and the 80,000-unit tank follows the 50,000-unit tank. Those infrastructure and tank researches do not require Quantum materials. The reputation radar, monument, conductive crystals and Quantum Composer unlock with Quantum materials. Quantum materials follows dirt archaeology and unicomp compression and unlocks the Composer, Quantrinum, conductive crystals, data crystals, Quantrinum repair, the reputation radar and the monument. Alien infusion follows Quantum materials and unlocks the Infuser plus infused mud, infused UC-A2 and Quantrinum infusion. Infused industrial utilities follows infusion and unlocks the beacon and `ye_center`. Quantrinum charges stay on Quantum power systems. Recipes that consume infused products follow infusion. Thermal smelting and orbital manufacturing do not require infusion or infused utilities. Yuoki agronomy, husbandry and Industrial packaging do not require Trade, Genetics or Quantum materials. Genetics follows Quantum materials. Third-generation industrial biology does not require Trade, and Trade does not require Genetics. Imported aquaculture and smoking requires Trade, Husbandry and Slag paving. Each specialist package follows the research that produces its biological input: meat packages with Husbandry, genetic packages with Genetics or Advanced genetics, the organic package with Industrial biology, and imported or smoked packages with Imported aquaculture and smoking. Empty packages, empty cans, canned corn and the basic fish package stay on Industrial packaging. Trade requires Industrial reputation, Quantum power systems and Industrial packaging, and it unlocks the Laika-Gate and the Trade Node together. Canned-corn containers and their export are reachable without Husbandry, Genetics, imported aquaculture or Mastery. Chemical science does not require Trade. A save upgrade cancels in-progress Quinityn research when a new prerequisite is unmet, preserves spent progress and completed technologies, and lets that research resume after the new gate. |
| Delayed discovery | Real force/character fixtures exercise the research-finished handler after a character changes force while staying on Quinityn. Discovery then completes the survey without another arrival event. Remote viewing, characterless presence and another force's discovery do not unlock it; duplicate delivery does not replay a completed survey. Player fields and force membership use the headless facade. |
| Separate tiers and icons | Head-assisted crushing/digging, machine upgrades, accumulators, factories, defenses, modules, robots and successive biological/armor tiers have separate prerequisite-linked owners. Native unlock tests cover plain versus assisted recipes and first versus second crusher. Research icons use representative items/machines, and <!-- guide-chapter-count -->145<!-- /guide-chapter-count --> native guide entries explain the progression. Ore washing no longer grants archaeology, unicomp compression, slag materials, or paving. |
| Individual modules | All 11 active module recipes have unique research owners. Recipe inputs and explicit ultimate-module prerequisites preserve each family and hybrid chain. First/second-tier costs, times and packs match the loaded vanilla technologies plus Quinityn science; every ancestor uses only Nauvis, space or Quinityn packs. Native research and reconciliation unlock each module independently and retain completed legacy research flags. |
| Bootstrap preservation | Eight crafting milestones separate crushing, pressing, compaction, alloying, structures, electronics, reactor fuel and factory access. Science is revealed by native mining of a Quinityn rock. Actual production verifies every manufacturing milestone and factory manufacture; rock discovery is checked both before and after this chain. Post-discovery empty-inventory closure still reaches local science, foundations and rockets. The finite budget now includes that factory and extra Circuit network research allowance. |

The constructive budget reserves **720 red, 520 green and 380 Quinityn packs**, the first factory, Fatmice, small electric motor and early machines, every milestone quantity again as extra margin, and 500 coal. It consumes **9,756 N4 and 4,555 F7**, below even the minimum starter target, without salvage or distant ore. The budget uses **100 finite rock flyash** for Power and Fatmice, then produces ash for the remaining 280 packs through unfiltered scrubbing with its real water/MF inputs. Three native starter samples contain 126, 242 and 200 ash and enforce a 100-unit minimum. This is a material budget; full-speed scrubbing needs additional water/power capacity as described in the progression guide. Reactor-fuel byproduct signs remain the economical early route; dedicated qualification is optional.

Existing foundation contracts, visit gates, native disposal (including rare items), infinite research, actual rocket construction/launch, upstream settings and loaded technology/recipe dependencies remain covered. [Archived engine-test log](../test-results.txt) is the 2026-10-07 snapshot, hand-edited through #49. The packaged `yuoki-quinityn_0.1.0.zip` also passes native save creation without the test harness. Reproduce the complete suite with `tools/test.py` as described in [development](development.md).

## Limits and save compatibility

Uni-touched Stomp-a-trons use installed Spidertron torso layers and cloned
stomper legs at half the original dimensions. The three color palettes follow
the approved concept, from pale N4 blue through lavender to royal violet, with
an original yellow sensor overlay. The headless engine can validate the assembly and behavior
but cannot render it. A [graphical capture pass on 2026-10-09](screenshots.md#capture-record)
inspected all three rendered sizes, stock layers, yellow sensors, body-to-leg
alignment and a short native walking interval with Factorio/Space Age 2.1.21
and the same pinned dependencies. No obvious separation or sensor placement
defect was observed in that interval; other orientations, animation states
and terrain traversal still need playtesting. The gallery contains actual
editor-staged screenshots; earlier concepts remain artistic references. Original stomper
health and damage remain; 3%, 7% and 11% replace the original 80% laser resistance.
Combat pacing and the one-tenth relative spawn weights still need playtesting.

Existing Quinityn variant nests gain the new offspring without replacing
existing entities. Old ordinary nests preserved on an older Quinityn save
retain their ordinary offspring. Other planets' native nests are unchanged.
The spawn guard also removes these hybrids from Quinityn nests transplanted
outside the planet, without triggering death effects or loot.

The research progression fixture verifies Y2 research leaves P3 and the research center locked, produces four Scientific Reputation signs through real radar crafting, and uses that supply to manufacture Y2 and P3 before unlocking the center. The 8080 remains locked until its own research. With 500 robots already stored, 499 native YI Logistiker crafts still cannot open advanced robot research; the 500th craft completes only the production milestone, for that force. Labs remain idle without chemical science and then complete the separate research with all required packs. Prototype checks verify the center's eight science packs, 5,000-unit cost and 40-second units. The fixture injects ingredients, energy and earlier completed technologies; it does not measure progression pacing or replace graphical balance testing.

The terrain images reviewed during development are sampled map schematics, not graphical-client screenshots. Research follows the native Fulgora crafting-trigger pattern rather than cheap red-only technologies; actual rendered list placement still requires client confirmation. Grey-purple rock tints, ash/soil transition artwork, revised soil/turf and dry-plant tints, native terrain seams, the map-generator UI itself, full visual clutter and tutorial layout still need graphical playtesting. Control membership and behavior are tested through the engine; hand-crafting menu clicks require a graphical player. The winding connection is built into the terrain expression for all seeds; native paths are tested on the listed cases. Overall balance across arbitrary seeds still needs playtesting.

Machine/lab/rocket fixtures inject ingredients and power to isolate operation. The dependency closure and finite budget independently establish local resource paths; no automated agent played a complete factory from landing to launch. The player-arrival boundary still uses the existing narrow facade because headless cannot construct a LuaPlayer.

Existing completed technologies, generated chunks, ore amounts and built stock are preserved. Recipes moved from broad unlocks into new tier technologies require the new research in existing development saves, including the first-factory milestone and the separate Fatmice/filter research tiers. Completed Materials remains completed. Y2 retains the existing advanced-factories technology ID, but P3, the research center and The 8080 now need their separate researches. Completed advanced robot research remains completed; otherwise craft 500 YI Logistikers after Yuoki robotics, then complete the more expensive lab research. Existing robot stock does not count toward the new milestone. The existing module technology IDs now retain speed 1, speed 2 and Mantis-S respectively; moved efficiency, productivity, combined, ultimate and quality recipes need their new individual researches. Completed Mastery does not automatically grant Green Ultimate. Use a **fresh map** to see the changed starter deposits, connected landing terrain, coastal cliffs and dead trees. Existing isolated landing areas are not retroactively terraformed. Existing surfaces retain saved map-generation settings, so use a newly created Quinityn surface for the new cliff prototype and enemy habitat overrides. Existing separator entities retain their ID and become primitive Cimotas; their input/output connection positions follow the Cimota, so existing pipes may need reconnecting. Move science manufacture into a Yuoki factory and supply flyash. Already-completed industrial science is preserved; new forces discover it from a Quinityn rock. Quinityn replaces the Fatmice startup toggle with its unfiltered-first and later-filter research tiers.

Other overhaul mods and future upstream dependency revisions remain outside the validated baseline. A full graphical playthrough is still needed for balance and polish.
