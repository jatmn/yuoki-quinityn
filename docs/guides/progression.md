# Quinityn progression

[Documentation index](../README.md)

The same progression is available inside Factorio through **<!-- guide-chapter-count -->145<!-- /guide-chapter-count --> Tips and Tricks chapters**, which appear at the relevant research milestones. Recipe and item links in those chapters open the game's own information views.

## Cimota conversion stages

The first full Cimota keeps the practical local resource loop. Its former 39
unlocks are assigned below; machine speed, recipe quantities and operating
surfaces are unchanged. The primitive, pre-science conversions remain separate.

| Stage | Requirement | Former Cimota unlocks |
| --- | --- | --- |
| Cimota reconstruction | Yuoki power; 100 red/green/Quinityn packs | 13: full machine, ocean unicomp solidification, crude reconstruction, and both directions for coal, iron ore, copper ore, stone and wood |
| Mineral reconstruction | Cimota and ore washing; 80 packs | 6: both directions for N4, F7 and uranium ore |
| Chemical conversions | Cimota and refining; 120 packs | 6: heavy oil, light oil, lubricant and petroleum gas to UC-A2, UC-A2 to plastic, and solid UC-A2 to liquid unicomp |
| Residue recovery | Cimota, crystal processing and washing; 100 packs | 5: slag, dry mud, toxic dust, blue crystals and contaminated water to UC-A2 |
| Vulcanus conversions | Mineral reconstruction and Vulcanus field survey; 150 packs | 4: both directions for calcite and tungsten ore |
| Fulgora conversions | Mineral reconstruction and Fulgora field survey; 150 packs | 4: both directions for scrap and holmium ore |
| Existing Maintenance workshops | Its existing requirements | 1: Krakon repair tool |

Each planetary field survey requires that force's discovery research and a
physically present character. A teammate's landing counts for the same force;
remote viewing, imported stock, another force's landing or discovery alone do
not. Visits may happen before Cimota research. After the survey, complete the
branch's lab research; arrival itself does not grant recipes. Both branches can
be earned by ordinary exploration without using any locked conversion.
**Calcite requires the Vulcanus visit too; Advanced asteroid processing is not
an alternate Cimota unlock.** The conversions may then operate on Quinityn.

Paired item directions stay together. The deliberate exception is ocean
solidification at the first tier versus later solid-to-liquid conversion:
the former is essential local feedstock, while the latter is an optional fluid
handling capability. Crude reconstruction also stays early for the oil-processing
milestone. Residues and upstream oil recovery are one-way recipes. The upstream
heavy-oil conversion setting remains authoritative.

On upgrade, completed Cimota and in-progress Cimota research retain their
progress. Moved recipes require the new research; stored resources and machines
are preserved. There is no blanket planetary unlock from old Cimota research or
inventory. A character already on a discovered destination can qualify when the
configuration reconciles. Historical visits were not recorded by older builds;
return to the planet if nobody is currently there. New surveys persist across
save/reload and follow native force research when forces merge.

## Arrive, then establish industry

Quinityn lies southwest of the sun. There is no direct route from Nauvis.
Discover Quinityn and at least one of its neighbors. The flight to Quinityn
is **32,000 km from Vulcanus** or **35,000 km from Fulgora**. You can pass
through either planet's orbit without landing there.

Discovery or remote viewing alone does not unlock Yuoki. A character must
land on Quinityn. The unlock belongs to the force, so teammates share it.
The initial spawn remains unchanged.

If a character changes to an undiscovered force while already on Quinityn, finishing discovery completes that force's survey without another landing. The same physical-character checks apply; remote viewing and characterless controllers do not count.

The world is an industrial wasteland: weathered soil, dead turf, dark ash, cracked slag, buried machinery, scattered industrial salvage, purple unicomp seas and smog. New-map terrain settings include **Unicomp liquid** (coverage and scale), **Quinityn cliffs** (enabled by default), independent **Quinityn enemy bases** and **Quinityn dead trees** (frequency, coverage and disable). The dry landing core remains protected from liquid and cliffs. Sparse purple dead and decaying trees provide wood outside the landing core. Surface pollution absorption is extremely low. Your machines' existing pollution emissions therefore matter to the biter population. Pollution is not artificially multiplied on other worlds.

The starting plateau provides **125,000–150,000 N4 and 125,000–150,000 F7**, in larger irregular patches whose positions, outline and richness vary by map seed. There are no natural iron, copper, coal, stone or crude-oil ore deposits. Mineable ash-coated rocks do provide normal stone, huge-rock coal, and small flyash samples. Large native starting ore patches are suppressed inside a 200-tile radius; modest distant N4/F7 deposits remain. The intended long-term resource source is unicomp conversion, not mining larger starter fields.

1. Mine N4/F7 or salvage. For salvage, select **Sort industrial salvage** (the scrap icon) in the Yuoki crafting tab, or run it in a Yuoki crusher; one scrap yields 2 N4, 2 F7, 2 stone and 1 wood. Hand-sort enough stone, carbon, iron ore, copper ore and emergency timber to build a furnace and early equipment. Those dressing recipes are **hand-crafting only**. Salvage sorting works by hand before a crusher can be built.
2. Smelt plates. A fresh force can trigger vanilla Steam power and Electronics by crafting plates, then build its first lab and make red science.
3. Make the burner separator from 10 iron plates, 5 copper plates and 10 stone. Pump the purple ocean into it and fuel it with raw F7 chunks (1 MJ each), wood or coal. It produces water without electricity. Crafting that machine also completes **Primitive surplus reconstruction**: the same primitive Cimota can turn 40 stone or 40 wood into 1 UC-A2, then 1 UC-A2 into 10 coal, iron ore or copper ore, with no Quinityn science. Each step takes 16 seconds at 0.5 crafting speed (32 seconds end to end). The full **Cimota reconstruction** path later uses 20 items per UC-A2 step at speed 2.0 (about 32× higher throughput and four times better item yield for wood-to-coal).
4. Crafting the primitive Cimota completes N4 and F7 crushing and unlocks the first crusher, wet crushing recipes and basic mining drill. Feed separated water to a boiler and steam engine; build poles, labs and assemblers. Produce 50 crushed N4 to unlock pressing and the heat form press, then follow the crafting milestones below to establish refined materials, Durotal structures and basic electronics.
5. Mine an ash-coated Quinityn rock after landing to reveal the science and dedicated sign recipes. This discovery works before or after factory research and only recognizes the two Quinityn rock types. Complete Fuelnium reactor fuel and First Yuoki factory research to manufacture the inputs and factory. Reactor-fuel manufacture awards Technic Signs. Research vanilla Circuit network for its arithmetic combinator; `ye_fassembly1` unlocks at First Yuoki factory, after making 20 basic chips. The science recipes are already exposed by rock discovery, but only the Yuoki factories can manufacture them. Five flyash, a Durotal block, compressed F7 and a sign produce five Quinityn research data packs in a Yuoki factory on Quinityn (that is the unmoduled yield; productivity modules in `ye_fassembly1`, `ye_fassembly2` and `ye_fassembly_sp` add bonus packs without extra ingredients). Only `ye_fassembly1`, `ye_fassembly2` and `ye_fassembly_sp` accept the new science category.
6. Use rock flyash to make the first packs: Yuoki power costs 60 and the separate **Fatmice air scrubbing** unlock costs 40, together requiring 100 flyash. Build a Fatmice and small electric motor for sustained collection, then research Cimota reconstruction. Solidify ocean unicomp in a Cimota and use the **existing Yuoki recipes** for ordinary resources. This replaces manual ore dressing for sustained production.

Eight manufacturing milestones use native crafting triggers after their prerequisites are complete. Science instead uses native rock mining after the field survey:

| Milestone | Prerequisites within Quinityn | Discovery or crafting trigger | Main unlocks |
| --- | --- | --- | --- |
| N4 and F7 crushing | Field survey | 1 primitive Cimota Restructor | First crusher, wet N4/F7 crushing, basic mining drill |
| N4 and F7 pressing | N4 and F7 crushing | 50 crushed N4 | Heat form press and refined N4/F7 |
| Durotal and Fuelnium compaction | N4 and F7 pressing | 30 refined N4 | Durotal blocks and Fuelnium |
| Rich dust and Orange Stuff | N4 and F7 pressing | 50 crushed F7 | Rich dust mixing and Orange Stuff smelting |
| Durotal structures and reinforced gears | Durotal and Fuelnium compaction | 20 Durotal blocks | Structural elements, pressure-proof elements and reinforced gears |
| Conductive wire and basic chips | Rich dust and Orange Stuff | 30 Orange Stuff | Conductive wire, chip plates and basic chips |
| Fuelnium reactor fuel | Durotal and Fuelnium compaction | 10 Fuelnium | Reactor fuel with Technic Sign byproducts |
| First Yuoki factory | Durotal structures and reinforced gears, Conductive wire and basic chips | 20 basic chips | First-tier MF components and first factory |
| Quinityn industrial science | Field survey | Mine an ash-coated Quinityn rock | Reveal industrial research data and dedicated Technic Sign qualification; factory still required to manufacture |

A constructive budget reserves 720 red packs, 520 green packs, 380 Quinityn data packs, two labs, the first Yuoki factory, a Cimota, a Fatmice, its small electric motor and 500 coal. Its first 100 Quinityn packs use 100 finite rock flyash to unlock Power and Fatmice; native generation checks require at least 100 near the landing area. The remaining 280 packs use renewable ash through the actual unfiltered water/MF recipe. Build the Fatmice before spending the remaining science budget on Cimota, Washing and Mineral reconstruction. The current material totals are recorded in [validation](../contributing/validation.md), before incidental salvage or remote deposits. This is a finite-material check, not a speedrun or an assertion that no additional defenses will ever be needed.

The new dedicated **Qualify a Technic Sign** recipe produces only one sign from 12 reinforced gears, 8 Durotal structures, 20 conductive wire and 4 basic Yuoki chips, with 30 seconds of recipe work. It unlocks with Quinityn industrial science and uses the same three factories on Quinityn. Reactor-fuel byproduct signs remain available and cheaper for the initial bootstrap.

The terrain uses warped coastlines and narrow connecting land corridors. There is no forced origin pond; find a natural shore for your first pump. Salvage forms dense clusters in sparse industrial districts, with two nearby starter clusters. Weathered soil and dead turf form broad remnants of the former natural surface between ash, rubble, cracked slag and buried machinery. Mixed ash-covered earth forms transition zones around those remnants, with cooler soil tones and irregular turf edges. Poisoned shrubs, dry tufts, withered grasses and ordinary stones are non-mineable ground decorations; volcanic fragments and machinery debris stay on their matching scarred terrain. Dead trees are slightly less dense by default. Unicomp blocks walking biters and spitters like ordinary water.

## Technology map

```mermaid
flowchart TD
  Discovery[Planet discovery - space science] --> Arrival[Physical landing / field survey]
  Arrival --> Materials[N4/F7 crushing - craft primitive Cimota]
  Materials --> Pressing[Pressing - make 50 crushed N4]
  Pressing --> Compacting[Compaction - press 30 refined N4]
  Pressing --> Alloying[Alloying - make 50 crushed F7]
  Compacting --> Structures[Structures - make 20 Durotal blocks]
  Alloying --> Electronics[Electronics - smelt 30 Orange Stuff]
  Compacting --> Fuel[Fuel processing - press 10 Fuelnium]
  Structures --> BasicFactory[First factory unlock - make 20 chips]
  Electronics --> BasicFactory
  Arrival --> Science[Industrial science - mine ash-coated rock]
  BasicFactory --> Production[Factory production of science]
  Fuel --> Production
  Science --> Production
  Production --> Power[Power - requires Quinityn science]
  Power --> Air[Fatmice air scrubbing]
  Air --> Filters[Reusable air filters]
  Washing --> Filters
  Engines --> Filters
  Production --> Excavation[Plain excavation]
  Production --> Washing[Plain washing]
  Washing --> Archaeology[Dirt archaeology]
  Excavation --> Archaeology
  Washing --> Compression[Rich-dust unicomp compression]
  Washing --> SlagMaterials[Slag materials and stone flour]
  SlagMaterials --> Paving[Slag paving]
  SlagMaterials --> Filters
  Excavation --> Tooling[Tool and drill-head processing]
  Washing --> Tooling
  Production --> Machining[Second crusher and form press]
  Power --> Cimota[Cimota reconstruction]
  Cimota --> Oil[Local crude oil milestone]
  Oil --> Components[Advanced components]
  Cimota --> Engines[Basic Mechanical Force]
  Engines --> Refining[Refining]
  Components --> Refining
  Refining --> Crystals[Crystal processing]
  Components --> Storage[First energy storage]
  Storage --> LargeAcc[Large accumulator]
  Storage --> FlywheelBuf[Flywheel buffer]
  LargeAcc --> Compensator[High-flow compensator]
  FlywheelBuf --> Compensator
  Crystals --> Quantum[Quantum materials]
  Storage --> Quantum
  Compensator --> Quantum
  Archaeology --> Quantum
  Compression --> Quantum
  Quantum --> Infusion[Alien infusion]
  Infusion --> Utilities[Infused industrial utilities]
  Quantum --> Thermal[Thermal smelting and charging]
  Engines --> Factories[Y2-Factory]
  Machining --> Factories
  Factories --> P3[P3-Factory - 1000 units]
  AdvancedEngines[Advanced engines] --> P3
  AdvancedModules[Yuoki speed module 2] --> P3
  P3 --> Center[Research center - 5000 units / 40 seconds]
  Mastery[Mastercrafted industry] --> Center
  Robotics[Yuoki robotics - includes chemical science] --> Network[8080 network expansion]
  Robotics --> RobotProduction[Craft 500 YI Logistikers]
  RobotProduction --> AdvancedRobots[Advanced robots - 1000 science units]
  Refining --> Crops[Crop production]
  Crops --> Animals[Husbandry]
  Factories --> Animals
  Animals --> Genetics[Genetics and DNA splicing]
  Quantum --> Genetics
  Genetics --> AdvancedGenetics[Advanced genetics]
  AdvancedGenetics --> Biology[Industrial biology]
  Infusion --> Reputation[Industrial reputation]
  FlywheelBuf --> Reputation
  Reputation --> Trade[Laika trade network]
  QuantumPower[Quantum power systems] --> Trade
  Crops --> Packaging[Packaging]
  Packaging --> Trade
  Trade --> TradeBiology[Imported aquaculture and smoking]
  Animals --> TradeBiology
  Paving --> TradeBiology
  Quantum --> Orbital[Orbital manufacturing]
```

The survey is a descendant of **Planet discovery Quinityn**, not an available starter technology. Discovery costs the normal space-age sciences and unlocks travel; only physical landing completes the survey. The eight crafting milestones and rock discovery consume no research packs. Materials is the first crushing milestone; factory manufacture still needs its production chain even if science has already been revealed. **Every pack-based Quinityn technology uses red, green and Quinityn packs** (later factories, robots, the research center and infinite research also use advanced packs). Prerequisite bridges and the local crude-oil milestone retain their specific technology requirements.

The broad base disciplines now cover their first usable production stage. Upgrades have separate research:

| Research | Prerequisites within Quinityn | Packs of each required science |
| --- | --- | --- |
| Fatmice air scrubbing | Yuoki power and infrastructure | 40 |
| Compressed coal fuel | Yuoki power and infrastructure | 40 |
| Loaded mixed fuel | Yuoki power and infrastructure | 60 |
| Mud residue fuel | Loaded mixed fuel, Ore washing and residue recovery | 40 |
| Durotal repair tools | Durotal and Fuelnium compaction, Quinityn industrial science | 40 |
| Stirling solar dish | Yuoki power and infrastructure | 40 |
| Alien solar collector | Stirling solar dish | 120 |
| Reusable air filters | Fatmice air scrubbing, Ore washing and residue recovery, Mechanical Force engineering, Slag materials and stone flour | 100 |
| Deep excavation | Quinityn industrial science, First Yuoki factory, Fuelnium reactor fuel | 50 |
| Ore washing and residue recovery | Quinityn industrial science, First Yuoki factory, Fuelnium reactor fuel | 40 |
| Dirt archaeology | Ore washing and residue recovery, Deep excavation | 60 |
| Rich-dust unicomp compression | Ore washing and residue recovery | 60 |
| Slag materials and stone flour | Ore washing and residue recovery | 60 |
| Slag paving | Slag materials and stone flour | 40 |
| Tool-assisted processing | Deep excavation, Ore washing and residue recovery | 80 |
| Advanced crushing and forming | Quinityn industrial science, First Yuoki factory, Fuelnium reactor fuel | 80 |
| Advanced industrial components | Reconstructed petrochemistry | 100 |
| Maintenance workshops | Tool-assisted processing, Advanced crushing and forming, Advanced industrial components, Yuoki logistics | 100 |
| Industrial energy storage | Yuoki power and infrastructure, Ore washing and residue recovery, Advanced industrial components | 100 |
| Large accumulator | Industrial energy storage | 80 |
| Flywheel buffer | Industrial energy storage | 80 |
| High-flow compensator | Large accumulator, Flywheel buffer | 80 |
| Crystal accumulator upgrades | Large accumulator, Quantrinum and advanced electronics | 160 |
| Mixed-oxide reactor engineering | Yuoki industrial refining, Advanced industrial components, Contract world defense, Advanced electric generation | 160 |
| Alien infusion | Quantrinum and advanced electronics | 200 |
| Infused industrial utilities | Alien infusion | 120 |
| Quantum power systems | Crystal accumulator upgrades, Mixed-oxide reactor engineering, Alien infusion | 250 |
| Industrial fluid handling | Mechanical force engineering | 80 |
| Y2-Factory | Mechanical force engineering, Advanced crushing and forming | 140 |
| P3-Factory | Y2-Factory, Advanced Mechanical Force engines, Yuoki speed module 2 | 1,000 |
| Yuoki research center | P3-Factory, Mastercrafted industry | 5,000 |
| Advanced Mechanical Force engines | Y2-Factory, Advanced industrial components | 180 |
| Advanced transport tubes | Mechanical force engineering, Advanced industrial components | 120 |
| Crystal and emulsion processing | Yuoki industrial refining, Ore washing and residue recovery, Slag materials and stone flour | 150 |
| Animal husbandry and aquaculture | Yuoki agronomy and biology, Y2-Factory, Industrial fluid handling | 160 |
| First-generation industrial biology | Animal husbandry and aquaculture, Quantrinum and advanced electronics | 200 |
| Second-generation industrial biology | First-generation industrial biology, Quantrinum and advanced electronics | 250 |
| Third-generation industrial biology | Second-generation industrial biology | 300 |
| Imported aquaculture and smoking | Laika trade network, Animal husbandry and aquaculture, Slag paving | 160 |
| Advanced industrial inserters | Yuoki logistics, Alien infusion | 160 |
| Yuoki robotics | Yuoki logistics, Alien infusion, Industrial energy storage | 180 |
| 8080 network expansion | Yuoki robotics | 300 |
| YI Logistiker production | Yuoki robotics | Craft 500 YI Logistikers; no packs |
| Advanced Yuoki robots | YI Logistiker production | 1,000 |
| Advanced industrial defenses | Contract world defense, Advanced industrial components, Industrial energy storage | 160 |
| Yuoki powered armor | Laika trade network, Advanced industrial defenses, Industrial energy storage, Eisenwulf laser turret, Alien infusion | 200 |
| Yuoki powered armor II | Yuoki powered armor, Crystal accumulator upgrades | 240 |
| Yuoki powered armor III | Yuoki powered armor II | 300 |
| Yuoki walker | Yuoki powered armor III, Mastercrafted industry | 400 |
| Advanced Yuoki walker | Yuoki walker | 500 |
| Yuoki speed module | Advanced industrial components, vanilla Modules | 50 |
| Yuoki speed module 2 | Yuoki speed module, Quantrinum and advanced electronics | 200 |
| Yuoki efficiency module | Advanced industrial components, vanilla Modules | 50 |
| Yuoki efficiency module 2 | Yuoki efficiency module, Quantrinum and advanced electronics | 200 |
| T&O productivity module | Advanced industrial components, vanilla Modules | 50 |
| Coolaid productivity module | T&O productivity module, Quantrinum and advanced electronics | 200 |
| Mantis-S productivity module | Coolaid productivity module, Alien infusion | 300 |
| Just Techanic! module | Yuoki speed module 2, Yuoki efficiency module 2 | 1,000 |
| Green Ultimate Product module | Yuoki efficiency module 2, Mastercrafted industry | 5,000 |
| Science Baby! module | Yuoki speed module 2, Yuoki efficiency module 2, Mantis-S productivity module, Mastercrafted industry | 5,000 |
| YI Quality Module | Mantis-S productivity module, vanilla Quality module 2, Mastercrafted industry | 5,000 |
| Industrial packaging | Yuoki agronomy and biology, Industrial fluid handling | 120 |
| Advanced electric generation | Yuoki power and infrastructure, Advanced industrial components, Mechanical force engineering, Yuoki industrial refining | 140 |
| Medium Generator-S | Advanced electric generation | 80 |
| Big Generator-S | Medium Generator-S | 80 |
| Huge Generator-S | Big Generator-S | 100 |
| High-capacity boiler | Yuoki power and infrastructure, Advanced industrial components, Mechanical force engineering, Yuoki industrial refining | 80 |
| High-pressure steam turbine | High-capacity boiler | 60 |
| Electric water generator | Yuoki power and infrastructure, Advanced industrial components, Mechanical force engineering, Yuoki industrial refining | 60 |
| Industrial fluid and electric infrastructure | Yuoki power and infrastructure, Advanced industrial components | 80 |
| 50,000-unit fluid storage | Industrial fluid and electric infrastructure | 40 |
| 80,000-unit fluid storage | 50,000-unit fluid storage | 60 |

Y2 research unlocks only the Y2-Factory at the existing point in the tree. P3 follows advanced engines and Yuoki speed module 2, costing 1,000 each of red, green, blue, purple, yellow and Quinityn science at 30 seconds per unit. Its module prerequisite requires space science. The research center follows P3 and Mastercrafted industry: **5,000 each of automation, logistic, military, chemical, production, utility, space and Quinityn science, at 40 seconds per unit**. Its free Scientific Reputation recipe moves with it. Existing factory ingredients stay unchanged: Scientific Reputation is available earlier as a byproduct of Quantrinum production and other recipes; the reputation radar and monument unlock with Quantrinum and advanced electronics. Y2 and local rockets remain reachable without importing space science; P3 and the center wait for an orbital science supply, but neither factory requires the research center for its ingredients.

Yuoki robotics unlocks only the basic roboport and two robots; The 8080 has its own 300-unit research. All three robot lab technologies require **chemical science as well as logistic science**, retaining red and Quinityn science. After Yuoki robotics, craft **500 YI Logistikers** to complete the force-wide production milestone. Existing stock does not count, and other forces do not share the progress. The milestone grants no robot recipes: advanced robots then cost **1,000 each of red, green, blue, purple, yellow and Quinityn science**. Robot lab research retains 20-second units.

Each of the **11 active Yuoki modules** has an individual research. Speed and efficiency have two tiers; productivity runs T&O → Coolaid → Mantis-S. Just Techanic! combines both second-tier speed and efficiency lines. Green Ultimate, Science Baby! and YI Quality are late standalone upgrades, following their relevant module lines and Mastercrafted industry. Their effects and crafting ingredients are unchanged.

Module science uses **Nauvis, space and Quinityn packs only**, with no other-planet science or research prerequisites:

| Module research | Science packs | Seconds per unit |
| --- | --- | --- |
| First speed, efficiency and T&O | Automation, logistic, Quinityn | 30 |
| Second speed, efficiency and Coolaid | Automation, logistic, chemical, space, Quinityn | 30 |
| Mantis-S | Automation, logistic, chemical, production, space, Quinityn | 60 |
| Just Techanic!, Green Ultimate, Science Baby!, YI Quality | Automation, logistic, chemical, production, utility, space, Quinityn | 60 |

Ordinary first and second tiers match vanilla module costs and timing in Factorio 2.1.21 + Space Age, with Quinityn science added. Later tiers use Nauvis production/utility science in place of other-planet science. The 5,000-unit capstones reflect their strong effects: Green Ultimate reduces consumption by 80%, Science Baby! adds 25% productivity, and YI Quality adds 10% quality plus 5% productivity at normal quality. YI Quality also follows vanilla Quality module 2, avoiding the other-planet gate on vanilla tier 3.

The tree separates **upgrades** while keeping related processing steps and same-tier variants together. For example, empty/charged battery cells are steps of one battery process; long, directional and underground transport variants are not successive machine tiers. Some optional products still need inputs from other industrial branches. Existing non-Yuoki research requirements on upstream unlocks are retained through automatic prerequisite bridges. The engine-generated [recipe manifest](../recipe-unlocks.json) records every assigned unlock for review.

**Quantrinum and advanced electronics** now starts with the 4 MW Quantum Composer
and its Quantrinum, conductive-crystal and data-crystal recipes. It requires
crystal processing, energy storage, the high-flow compensator, dirt archaeology
and rich-dust unicomp compression so its initial feedstocks are available.
The reputation radar, monument and Quantrinum repair tools remain here.
**Thermal smelting** follows this material stage: its charger costs 75 data
crystals, and its research keeps the charger, hot blocks, smelter and three
initial smelts together. Infusion is not required for this branch or local rockets.

**Alien infusion** is a separate 200-unit research. It supplies the 100 MW Infuser
and all three initial operations: dry mud, compressed UC-A2 and Quantrinum
infusion. The machine consumes a Composer, full Cimota, formpress and two
Fuelnium reactors; Quantrinum infusion also uses conductive crystals from the
Composer. **Infused industrial utilities** then costs 120 units and opens the
beacon and Fuseing Center Core. Charged Quantrinum moves with its reactor to existing
**Quantum power systems**. Infused-material consumers (smart inserters, robots,
Mantis-S, powered armor, D-ZTT, quantum power and mastery) now require Alien
infusion. These new researches use red, green and Quinityn science at 20 seconds
per unit; recipe ingredients and machine power costs are unchanged.

Completed Quantum research and placed buildings remain on save upgrades;
recipes moved to Infusion, utilities or quantum power wait for their new owner
research, including recycling bridges. The broad Quantum tip and new
research-tier tips describe this sequence. Animated demonstrations for these
final stages remain part of [the tutorial work in #24](https://github.com/jatmn/yuoki-quinityn/issues/24).

## Crops, husbandry, genetics and imported species

Agriculture keeps ordinary corn and Vugar, seeds, oil, cellulose, synthetic wood
and sugar. **Husbandry** adds meat farms, pools and initial animal DNA made by
ordinary crafting from logistic and chemical science packs. Grow meat, blood
and slurry, then use slurry for the enriched corn/Vugar recipes. Basic fish
breeding remains here, but needs starter raw fish brought from elsewhere:
Quinityn's unicomp sea contains no raw fish. Neither early technology requires
Quantum or Trade.

**Genetics** now follows Quantum materials as well as Husbandry. The Composer
can build its DNA splicer, using Scientific Reputation from Quantum production.
The splicer recovers DNA from meat and blood and supplies first-generation
Krakon, plant cells and substrate. **Advanced genetics** keeps second-generation
livestock, carnivorous plants and the specialized feed for faster breeding;
**Industrial biology** keeps the third generation and organic-metal processing.
These DNA, food and output loops remain independent of Trade.

**Trade** grants both the Laika-Gate and Trade Node: the node consumes a complete
gate. Industrial reputation supplies its first 10 Fame, Quantum power supplies
its accumulator, and Packaging supplies the first canned-corn export.
**Imported aquaculture and smoking** follows Trade, Husbandry and Slag paving,
costing 160 red, green and Quinityn packs at 20 seconds per unit. It groups
Krutag starter DNA, PT-ishys/Ji-Ribu-s starter imports, their three pool recipes,
white feed and the smoker with its meat/fish recipes. Slag paving supplies the
smoker's brick tiles; Husbandry supplies pools and raw meat. Smoked fish uses
Ji-Ribu-s. Krutag no longer appears in Advanced genetics before its import source.
Recipe ingredients, outputs and machine stats are unchanged.

Completed technologies and placed machines remain on save upgrades. Moved
recipes and their recycling effects require their new owners. The broad
Agriculture/Trade chapters and generated biology tips describe these steps
and now include native process demonstrations. See the
[biology and trade demonstration coverage](biology-demonstrations.md) for the 18
affected tips, recipe sequences and supplied-preview limitations. Other
process families remain tracked in [#24](https://github.com/jatmn/yuoki-quinityn/issues/24).

## Reputation, trade and local science manufacture

**Industrial reputation** follows Alien infusion and Flywheel storage. Build
the Ancient Monument (`y-fame-gen`) from an Infuser, flywheel and 100 UC-A2. At its normal speed
and 2 MW working draw it makes one Fame in 1,800 seconds without material inputs,
or in 900 seconds from 25 Technic Signs. Reserve ten Fame for the first gate.
No trade machine or Mastery is required to generate this startup stock.

Trade requires Reputation, Quantum power and Packaging. Build the Laika-Gate,
then either trade there or consume it to build a Trade Node. Export four cans
of corn for 400 Merchant Signs and 16 military science packs. One Merchant Sign
imports four sealing; ten import one canning-metal sheet. These first exchanges
work without Husbandry or Genetics. Fame, Merchant Signs, Technic Signs and
Scientific Reputation are different resources; collect every contract output.

Later exchanges follow the goods they consume:

| Research | Prerequisites | Exchange capability |
| --- | --- | --- |
| Imported aquaculture and smoking | Trade, Husbandry, Slag paving | Imported starters, fish/meat/blood exchanges and all four later canned-food exports |
| Genetic product exports | Trade, Genetics | Substratin, Omtrinit and spliced-cell packages |
| Advanced genetic exports | Genetic product exports, Advanced genetics | Verotin (also consumes Fame) and Karnis packages |
| Organic metal exports | Advanced genetic exports, Industrial biology | Organic-metal packages |

These export technologies do not move genetic production behind Trade.
Mastery retains the ultimate trader together with direct Merchant Sign
generation: 50 MW and 30 seconds per sign, without material inputs. Its other
mastercrafted upgrades remain together.

Five separate Cimota researches unlock local manufacture after the corresponding
vanilla science technology and their ingredient capabilities:

| Cimota research | Additional Quinityn capabilities | Recipe |
| --- | --- | --- |
| Chemical science | Cimota, Advanced components | Reactor fuel, basic chips and engine units → chemical packs |
| Military science | Cimota, Advanced defense, Hardic walls | Hardic walls and ammunition → military packs |
| Production science | Cimota, Tooling, Productivity module, Logistics | Toolheads, modules, inserters and signs → production packs |
| Utility science and Scientific Reputation | Cimota, Energy storage, Advanced components; also vanilla production/military science | Batteries, chips, MF components and signs → utility packs; separate ordinary crafting consumes six ground science types for Scientific Reputation |
| Space science | Trade and Orbital manufacturing | 6,000 Merchant Signs → 6 space packs |

Space conversion still needs the first vanilla orbital-science milestone.
The other four science steps do not require Trade. Recipe quantities, machines
and power costs are unchanged. Water, power, Quinityn science and local rockets
remain reachable without trading or Mastery.

On upgrade, completed Trade and Mastery remain completed, as do existing
entities and stock. Moved effects follow their new owners, including recycling
bridges; an already completed old technology does not grant a new research.

## Packaging and early exports

**Industrial packaging** still follows Agriculture and Fluid handling. Its four
recipes make empty packages, empty cans, canned corn and basic fish packages.
The Can Machine and ice/coolant-container loop remain in Fluid handling.
Basic fish packaging accepts brought raw fish; Quinityn has no local starter.
Canned corn provides a local export to earn Merchant Signs at Trade without
Husbandry, Genetics or imported species. Make cans in the Form Press, can corn
in the Can Machine, then export it through the Trade Node.

Specialized packaging now unlocks with its contents:

| Research | Packaging |
| --- | --- |
| Husbandry | Raw and cooked meat |
| Genetics | Omtrinit, Substratin and spliced cells |
| Advanced genetics | Verotin and Karnis (chitrotin) |
| Industrial biology | Organicum Ferrum |
| Imported aquaculture and smoking | Krutag packages; PT-ishys, Krutag, smoked meat and smoked fish cans |

Husbandry keeps its existing Agriculture, Advanced factories and Fluid handling
prerequisites. Research Packaging separately for the containers used by later
products; cooling remains in Fluid handling. Packaging itself never requires
the animal, genetic or imported-species branches; Trade follows Packaging,
Industrial reputation and Quantum power. Recipes, machine stats and export
returns are unchanged.

On upgrade, completed Packaging and biological research stay completed.
Specialized recipes and recycling wait for their corresponding branch if it
was not researched. Existing packages and placed machines remain. The Packaging
tip now demonstrates containers, canned corn and cooled fish; later biology tips
show their own packaging, and Trade demonstrates the canned-corn export.

## Flyash, clean air and discovery

Mine ash-coated Quinityn rocks for the first 100 flyash, then research Power and
Fatmice air scrubbing to sustain science. Reusable filters arrive later.
The [flyash and clean-air guide](flyash.md) covers rock yields, filter loops,
factory ratios, water and power budgets, and the tradeoff between science and fuel.

## Water and disposal

The ocean is the actual `y-liquid-uc2` fluid. The primitive Cimota converts 1 fluid into 100 water with a 2-second recipe at 0.5 crafting speed: 100 water every 4 seconds, at 180 kW of burner power. The same machine can run primitive surplus conversions (stone or wood to UC-A2, then UC-A2 to coal, iron ore or copper ore) after you craft it, without Quinityn science; water separation is unchanged. It uses the Cimota building and icon, with the previous separator identifier retained for save compatibility. Water and unicomp networks must remain separate. The full Cimota Restructor after **Cimota reconstruction** remains faster and more efficient for the same basic conversions and adds ocean solidification and advanced recipes. Later machinery can scale or replace bootstrap infrastructure using the existing mod recipes.

Items dropped into unicomp are destroyed by the same native tile capability used by lava. A shore inserter can dispose of surplus. This gives no resource refund and does not reduce the sea. Filter disposal to protect science, fuel and seed reserves. Item quality does not prevent disposal.

## Foundations and expansion

Only **Durotal foundations** cover unicomp seas. Ordinary landfill, normal foundation and other built-in paving do not. The starting plateau supports the bootstrap until this research becomes available after industrial refining.

In a Yuoki form press **on Quinityn**:

- 2 Durotal structure elements
- 1 pressure-proof element
- 5 Orange Stuff
- 10 stone bricks
- Result: **4 Durotal foundations**, in 8 seconds

You can export Durotal foundations anywhere normal foundations work. On Aquilo, place them directly on the ammoniacal ocean or brash ice in place of ice platforms. Frozen Durotal foundations thaw back into Durotal foundations, and mining returns the Durotal item. This does not change the vanilla foundation recipe or unlock Aquilo's other technology.

## Local oil and rockets

A local production run that conservatively withholds prior Oil processing would otherwise be stuck at Oil processing because that vanilla technology asks for crude-oil mining. Quinityn has no oil deposit. The alternate local technology instead requires crafting 80 crude oil after Cimota and Oil gathering; completing it grants the normal Oil processing technology.

Follow the vanilla chemistry and rocket prerequisites with locally reconstructed resources. Steel, plastic, sulfuric acid, engines, circuits, concrete, low density structures, processing units and rocket fuel all have local production paths. Trade and incoming platform supplies are **not required** for the rocket-material dependency proof.

**Mechanical Force engineering** explicitly unlocks the existing alternative fuel chain: `y-waste-condense` turns **150 flyash into 2 mixed fuel and 1 Green Sign**; `y_mixedfuel2rocketfuel` turns **10 mixed fuel into 1 rocket fuel** in a chemical plant. This costs **750 flyash per rocket fuel**, now competing with 750 science packs. One fully supplied unfiltered Fatmice needs 25 minutes to collect that ash; a filtered capture/washer pair needs 20 minutes 50 seconds. Reserve science feed first and route only surplus ash to fuel. Normal rocket fuel remains available.

Orbital manufacturing later offers local variants using Durotal structures and Yuoki chips. You can launch before completing every optional Yuoki discipline by using the vanilla component recipes. Launching and interplanetary travel still use normal Space Age platform rules; this addon does not conjure a rescue platform.

## Persistent endgame use

Quinityn research data can only be manufactured on Quinityn. Export it to a central research world, or import the other sciences and run labs locally.

Two technologies repeat indefinitely:

- **Quinityn extraction productivity:** +10 percentage points of mining productivity each level.
- **Yuoki plasma amplification:** +10 percentage points of plasma ammunition damage each level.

Each level costs `1000 × 1.5^(level − 1)` units. Each unit takes 60 seconds at base research speed and consumes two Quinityn packs plus one each of red, green, blue, purple, yellow and space science. Neither benefit runs into a recipe-productivity cap. Continuous planet science production remains useful after all finite technology is complete.

## Existing saves and compatibility

New and existing forces are reconciled on configuration changes. Already researched Quinityn unlocks are retained. Unrelated recipe flags are preserved. A force already physically on the planet receives its survey; a new or unvisited force remains gated. Native force-merge research behavior is followed.

This development revision of 0.1.0 changes newly generated chunks. Already explored terrain and existing ore amounts are preserved; generate a new map to evaluate the revised starter layout. Placed separators retain their IDs and become primitive Cimotas. Move science production into a Yuoki factory and supply flyash. Existing completed science research is preserved. New forces must mine a Quinityn rock; new research separates Fatmice and filters from the old Engines unlock. Existing generated chunks remain unchanged: use a fresh Quinityn surface to see its new rock placement settings.

Adding the mod does not erase previously built Yuoki machines, items or ore patches from an existing save. Existing stock and queued machine crafting are not confiscated. For the intended discovery balance, use a save that has not already established Yuoki industry. The upstream optional starting suit is forced off because it bypasses the visit gate.

The supported baseline is the required Yuoki/Engines/Space Age set. Other overhaul mods, separate Yuoki tech-tree mods, alternative-start mods and later dependency revisions need separate compatibility testing.

### Updating an existing development save

Completed technologies stay completed. Recipes moved into the new upgrade technologies require those new technologies to be researched; this deliberately replaces the old bulk unlocks. Existing buildings and items remain. If you already completed **Yuoki power and infrastructure**, **Industrial energy storage** or **Advanced electric generation**, those technologies stay completed; recipes that moved wait for the new technologies; placed machines and items stay. Discovery and arrival are required for a new force; debug teleporting an undiscovered force is not a supported starting-planet mode.

Completed ore washing and residue recovery stays completed and keeps the dirt washer, pure-ore smelting, and contaminated-water and mud handling. Archaeology, rich-dust unicomp compression, slag materials, and slag paving are new research; their recipes stay locked until that research is done. Buildings and items already placed are not removed.
