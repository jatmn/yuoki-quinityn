# Changelog

## [0.1.8](https://github.com/jatmn/yuoki-quinityn/compare/v0.1.7...v0.1.8) (2026-12-20)


### Bug Fixes

* **terrain:** allow Durotal foundations on Aquilo ([#111](https://github.com/jatmn/yuoki-quinityn/issues/111)) ([4542f21](https://github.com/jatmn/yuoki-quinityn/commit/4542f21c2a5f6d4323922cfaf048b6a3f19a4243))

## [0.1.7](https://github.com/jatmn/yuoki-quinityn/compare/v0.1.6...v0.1.7) (2026-12-19)


### Features

* **planet:** move Quinityn southwest and reroute space travel ([#110](https://github.com/jatmn/yuoki-quinityn/issues/110)) ([54fc398](https://github.com/jatmn/yuoki-quinityn/commit/54fc398edc1aa294b8742482c03115a163cd1814))


### Bug Fixes

* **logistics:** default dependency fluid barrels to Quinityn ([#108](https://github.com/jatmn/yuoki-quinityn/issues/108)) ([1d2179b](https://github.com/jatmn/yuoki-quinityn/commit/1d2179b662716028c01e8cbdf557b71f0697e6dc))


### Tests

* **locale:** require matching keys and placeholders ([#107](https://github.com/jatmn/yuoki-quinityn/issues/107)) ([ff0c4f1](https://github.com/jatmn/yuoki-quinityn/commit/ff0c4f156eafa2a2cc8f831c44011c4f4eaeeca5))

## [0.1.6](https://github.com/jatmn/yuoki-quinityn/compare/v0.1.5...v0.1.6) (2026-12-13)


### Features

* **planet:** add an optional Quinlan name for Quinityn ([#105](https://github.com/jatmn/yuoki-quinityn/issues/105)) ([a092754](https://github.com/jatmn/yuoki-quinityn/commit/a092754e0e1bf6cc7d708f34758e57e99bfc5373))


### Bug Fixes

* **logistics:** default Yuoki platform requests to Quinityn ([#104](https://github.com/jatmn/yuoki-quinityn/issues/104)) ([f81bc34](https://github.com/jatmn/yuoki-quinityn/commit/f81bc342f0cf160f5aa2a21311c8229ee323f1a2))

## [0.1.5](https://github.com/jatmn/yuoki-quinityn/compare/v0.1.4...v0.1.5) (2026-12-13)


### Bug Fixes

* **ci:** port Engines release-metadata backlog fixes ([#101](https://github.com/jatmn/yuoki-quinityn/issues/101)) ([9664977](https://github.com/jatmn/yuoki-quinityn/commit/9664977c865e03a7e9cb30c4b427cf4d1c9c7215))
* **locale:** restore research names and match Yuoki’s five languages ([#103](https://github.com/jatmn/yuoki-quinityn/issues/103)) ([497ac01](https://github.com/jatmn/yuoki-quinityn/commit/497ac01c580736626af0acc70507927a2eed82f0))
* **release:** sync shared note, date, and restamp guards ([#100](https://github.com/jatmn/yuoki-quinityn/issues/100)) ([9440e80](https://github.com/jatmn/yuoki-quinityn/commit/9440e800af58725a87c30957c35af905b6bcc396))
* **release:** use the merge date and refresh portal listings ([#89](https://github.com/jatmn/yuoki-quinityn/issues/89)) ([60521d6](https://github.com/jatmn/yuoki-quinityn/commit/60521d60124e53d1afccb893429685ff94a359a8))


### Tests

* **release:** keep the committed publish date, not created_at ([#96](https://github.com/jatmn/yuoki-quinityn/issues/96)) ([63c5d9f](https://github.com/jatmn/yuoki-quinityn/commit/63c5d9f5d2e30aa647ff1bab43e6141584624d20))
* **releases:** derive newest changelog date in stable date test ([#102](https://github.com/jatmn/yuoki-quinityn/issues/102)) ([9827bdf](https://github.com/jatmn/yuoki-quinityn/commit/9827bdfc4b99a04bb708431f97c2a044a474ca0f))


### CI

* **release:** retire nightly releases ([#93](https://github.com/jatmn/yuoki-quinityn/issues/93)) ([12362fa](https://github.com/jatmn/yuoki-quinityn/commit/12362fa1f16ae570990eb43396526514b262087d))
* **release:** stamp Pacific refresh date in changelog and info.json ([#97](https://github.com/jatmn/yuoki-quinityn/issues/97)) ([8c87868](https://github.com/jatmn/yuoki-quinityn/commit/8c878685a27df1096fe6783fe861b75f79f6d768))
* **release:** sync hardened release metadata from Yuoki ([#99](https://github.com/jatmn/yuoki-quinityn/issues/99)) ([c647917](https://github.com/jatmn/yuoki-quinityn/commit/c64791772d93836cb1172ccb6f70ce1896d80e38))

## [0.1.4](https://github.com/jatmn/yuoki-quinityn/compare/v0.1.3...v0.1.4) (2026-12-06)


### Bug Fixes

* **production:** allow modules for Durotal low density structures ([#87](https://github.com/jatmn/yuoki-quinityn/issues/87)) ([8c642fc](https://github.com/jatmn/yuoki-quinityn/commit/8c642fcafa7e10e223bcd49eb9f789639c831f8e))
* **production:** allow productivity and quality for Yuoki processing units ([#86](https://github.com/jatmn/yuoki-quinityn/issues/86)) ([bccc2d6](https://github.com/jatmn/yuoki-quinityn/commit/bccc2d64c884dd45b02ad10d6c8c489705afc59e))


### CI

* enable owner-only Pullfrog reviews ([#85](https://github.com/jatmn/yuoki-quinityn/issues/85)) ([e997229](https://github.com/jatmn/yuoki-quinityn/commit/e9972299d1e84a374837c0bf00c6588d5a35319c))
* **release:** assemble player changelogs from per-PR notes ([#88](https://github.com/jatmn/yuoki-quinityn/issues/88)) ([5ef021b](https://github.com/jatmn/yuoki-quinityn/commit/5ef021b83a6b9ee413940198e7d8f42fee5ae132))
* update Pullfrog to v0.1.122 ([#83](https://github.com/jatmn/yuoki-quinityn/issues/83)) ([290aa11](https://github.com/jatmn/yuoki-quinityn/commit/290aa1103af221e1bd3ba1c5283fe4586b0299dc))

## [0.1.3](https://github.com/jatmn/yuoki-quinityn/compare/v0.1.2...v0.1.3) (2026-11-02)


### Features

* **compat:** add optional Milestones preset addon ([#82](https://github.com/jatmn/yuoki-quinityn/issues/82)) ([3ce4c56](https://github.com/jatmn/yuoki-quinityn/commit/3ce4c56130ea5614137579476b75416ff50fa2ae))


### Bug Fixes

* **compat:** preserve Mining Drones selector ownership ([#79](https://github.com/jatmn/yuoki-quinityn/issues/79)) ([58ae524](https://github.com/jatmn/yuoki-quinityn/commit/58ae5249ef835ef65728570b3e4be839ab1c7cf0))


### CI

* **release:** wait for the portal listing after a stable upload ([#77](https://github.com/jatmn/yuoki-quinityn/issues/77)) ([866a628](https://github.com/jatmn/yuoki-quinityn/commit/866a628ecbc75116d30e874e60951601b3d88f87))

## [0.1.2](https://github.com/jatmn/yuoki-quinityn/compare/v0.1.1...v0.1.2) (2026-11-02)


### Bug Fixes

* **production:** build Primitive Cimota conversions with the Yuoki atomics helper ([#72](https://github.com/jatmn/yuoki-quinityn/issues/72)) ([86e7f38](https://github.com/jatmn/yuoki-quinityn/commit/86e7f38e947ac1f598dee191b906e339ce0300ae)), closes [#70](https://github.com/jatmn/yuoki-quinityn/issues/70)
* **production:** let the primitive Cimota upgrade to the full Cimota ([#71](https://github.com/jatmn/yuoki-quinityn/issues/71)) ([c59ab3d](https://github.com/jatmn/yuoki-quinityn/commit/c59ab3d253f2eff306a16841faa3be2b2b069606))
* **production:** organize Quinityn Factoriopedia families ([#76](https://github.com/jatmn/yuoki-quinityn/issues/76)) ([5411f0c](https://github.com/jatmn/yuoki-quinityn/commit/5411f0c82c45bf5d5f05c021dae365e0ac1808ec))
* **production:** split Primitive Cimota conversions into direction rows ([#75](https://github.com/jatmn/yuoki-quinityn/issues/75)) ([de4f663](https://github.com/jatmn/yuoki-quinityn/commit/de4f6632d128b46c9600e5603b39699eab26dd4f)), closes [#70](https://github.com/jatmn/yuoki-quinityn/issues/70)

## [0.1.1](https://github.com/jatmn/yuoki-quinityn/compare/v0.1.0...v0.1.1) (2026-11-01)


### Features

* **enemies:** add Quinityn-only contaminated colonies ([#18](https://github.com/jatmn/yuoki-quinityn/issues/18)) ([4a64a0d](https://github.com/jatmn/yuoki-quinityn/commit/4a64a0df1548e6a764eea31d48f3414061118d48))
* **enemies:** add Quinityn-only Uni-touched Stomp-a-trons ([#20](https://github.com/jatmn/yuoki-quinityn/issues/20)) ([c0c387e](https://github.com/jatmn/yuoki-quinityn/commit/c0c387ec9ce86877a73df45f358ce652f2da3f04))
* **production:** sort industrial salvage in Yuoki crushers ([#45](https://github.com/jatmn/yuoki-quinityn/issues/45)) ([172d41b](https://github.com/jatmn/yuoki-quinityn/commit/172d41bbb795fceabac7c5d36597f1fb4578845c))
* **progression:** add pre-science primitive Cimota surplus conversions ([#44](https://github.com/jatmn/yuoki-quinityn/issues/44)) ([9505b53](https://github.com/jatmn/yuoki-quinityn/commit/9505b532c111a33c7a7b41581eba4517c742d444))
* **progression:** separate factory, robot and module research ([#7](https://github.com/jatmn/yuoki-quinityn/issues/7)) ([cc06e32](https://github.com/jatmn/yuoki-quinityn/commit/cc06e327005c73ce92df126fe3571daa56069ad5))
* **progression:** separate quantum materials and infusion ([#55](https://github.com/jatmn/yuoki-quinityn/issues/55)) ([a4c65e5](https://github.com/jatmn/yuoki-quinityn/commit/a4c65e54492bd6ccddae383fed1528780ba663bc))
* **progression:** split ore washing into four follow-up researches ([#46](https://github.com/jatmn/yuoki-quinityn/issues/46)) ([0865bf6](https://github.com/jatmn/yuoki-quinityn/commit/0865bf6ec8d3953dbe61a967fa6ae9f8276b4df3))
* **progression:** stage defense walls and specialized weapons ([#52](https://github.com/jatmn/yuoki-quinityn/issues/52)) ([97853e3](https://github.com/jatmn/yuoki-quinityn/commit/97853e3ac6030518768b4e4ce12fbb14567ed6f4))
* **progression:** stage logistics storage apart from requester and buffer chests ([#51](https://github.com/jatmn/yuoki-quinityn/issues/51)) ([774ee00](https://github.com/jatmn/yuoki-quinityn/commit/774ee00a27f87fa562a6e0050bc52dbe66fd8111))
* **progression:** stage mechanical-force engines and transmission ([#50](https://github.com/jatmn/yuoki-quinityn/issues/50)) ([596578d](https://github.com/jatmn/yuoki-quinityn/commit/596578d3e229f37084557f68bc9123dbf8a5f5bf))
* **progression:** stage power, storage and generator research ([#47](https://github.com/jatmn/yuoki-quinityn/issues/47)) ([9608d68](https://github.com/jatmn/yuoki-quinityn/commit/9608d687dc1a010456a86607757a2ea11fb30083))
* **progression:** stage refining by processing capability ([#48](https://github.com/jatmn/yuoki-quinityn/issues/48)) ([e98b903](https://github.com/jatmn/yuoki-quinityn/commit/e98b9034a3e8d20cc964384774e389e5c5c29091))
* **progression:** stage tank capacities and move quantum utilities ([#49](https://github.com/jatmn/yuoki-quinityn/issues/49)) ([259fc64](https://github.com/jatmn/yuoki-quinityn/commit/259fc6400c5e46a32a6dcb1604ae57d164acf92e))
* **progression:** tie Quinityn science to flyash recovery ([#4](https://github.com/jatmn/yuoki-quinityn/issues/4)) ([1f78ba4](https://github.com/jatmn/yuoki-quinityn/commit/1f78ba4d19456ce4c36a0ab25cce6edae666603b))
* **tutorials:** demonstrate Quinityn progression in native tips ([#60](https://github.com/jatmn/yuoki-quinityn/issues/60)) ([bd2434a](https://github.com/jatmn/yuoki-quinityn/commit/bd2434a690b0de58566be1b95bfb5494cf4ca5c1))


### Bug Fixes

* add Quinityn thumbnail and README artwork ([#16](https://github.com/jatmn/yuoki-quinityn/issues/16)) ([e1c100d](https://github.com/jatmn/yuoki-quinityn/commit/e1c100de69af8b1927ad2d9acce62d8806cd5c18))
* **compat:** clear Factorio 2.1.24 unused prototype data and refresh pins ([#67](https://github.com/jatmn/yuoki-quinityn/issues/67)) ([01f73a3](https://github.com/jatmn/yuoki-quinityn/commit/01f73a39c50e673099ffd73a1c23f480543560e0))
* **compat:** preserve Transport Drones recipe ownership ([#64](https://github.com/jatmn/yuoki-quinityn/issues/64)) ([cf21fd1](https://github.com/jatmn/yuoki-quinityn/commit/cf21fd14ff291a5f4be2adb63e75ca19ef4303cd))
* **enemies:** give Uni-touched variants distinct violet shades ([#19](https://github.com/jatmn/yuoki-quinityn/issues/19)) ([a50d625](https://github.com/jatmn/yuoki-quinityn/commit/a50d6258ba9cb599670287a739c8be574e8269f1))
* **production:** allow productivity modules on industrial research data ([#43](https://github.com/jatmn/yuoki-quinityn/issues/43)) ([1a1f280](https://github.com/jatmn/yuoki-quinityn/commit/1a1f280ab839430cc4b9c278e70a0b737987ed26))
* **progression:** align biology with trade and quantum dependencies ([#56](https://github.com/jatmn/yuoki-quinityn/issues/56)) ([9194742](https://github.com/jatmn/yuoki-quinityn/commit/919474259308b2189beb6617cb21f80a3fa29840))
* **progression:** separate trade from local manufacturing ([#59](https://github.com/jatmn/yuoki-quinityn/issues/59)) ([b20a8d4](https://github.com/jatmn/yuoki-quinityn/commit/b20a8d49ec0ef6826d7186e1da0caef56c2d6c53))
* **progression:** stage Cimota conversions behind earned planet visits ([#65](https://github.com/jatmn/yuoki-quinityn/issues/65)) ([cb3a26d](https://github.com/jatmn/yuoki-quinityn/commit/cb3a26d75988ff01736c8965b79e1ccee4422f50)), closes [#63](https://github.com/jatmn/yuoki-quinityn/issues/63)
* **progression:** stage packaging with its production branches ([#58](https://github.com/jatmn/yuoki-quinityn/issues/58)) ([d5a501f](https://github.com/jatmn/yuoki-quinityn/commit/d5a501fdbf7c72eeeaba80dca9c0be8c5ae7618b))
* **progression:** stop research blocked by upgraded prerequisites ([#57](https://github.com/jatmn/yuoki-quinityn/issues/57)) ([5356cd9](https://github.com/jatmn/yuoki-quinityn/commit/5356cd9df263f3069e15900ffb28fbd8433b30d2)), closes [#54](https://github.com/jatmn/yuoki-quinityn/issues/54)
* **progression:** unlock rocket travel from Quinityn discovery ([#40](https://github.com/jatmn/yuoki-quinityn/issues/40)) ([1fc3b5f](https://github.com/jatmn/yuoki-quinityn/commit/1fc3b5ff30995d38f8c3666f2cfc999556eadc2a))
* **recipes:** group Quinityn recipes with their product families ([#42](https://github.com/jatmn/yuoki-quinityn/issues/42)) ([5d14509](https://github.com/jatmn/yuoki-quinityn/commit/5d14509276311ba4b2a2624848d96177ca2856fe))
* **research:** respect hidden Yuoki inserter variants ([#8](https://github.com/jatmn/yuoki-quinityn/issues/8)) ([0172d76](https://github.com/jatmn/yuoki-quinityn/commit/0172d761e5f76debacdcc2778de1dd2b06b50fa3))
* tint placed Primitive Cimota Restructor purple ([#41](https://github.com/jatmn/yuoki-quinityn/issues/41)) ([db437a5](https://github.com/jatmn/yuoki-quinityn/commit/db437a518e3f1db4e1a5ace793f24a6d5ba0b7c9))


### Documentation

* **changelog:** prepare existing notes for the first automated release ([d940060](https://github.com/jatmn/yuoki-quinityn/commit/d9400601e51e945eec8f8df443939bc48606589b))
* fix references in packaged documentation ([c308d2e](https://github.com/jatmn/yuoki-quinityn/commit/c308d2e621b921f308be6734d18e05236255f70a))
* link Quinityn's original lore source ([0f7b1db](https://github.com/jatmn/yuoki-quinityn/commit/0f7b1dbf96b4955e7fd1732d471f0a2eef004c55))
* link Quinityn's original lore source ([57e9417](https://github.com/jatmn/yuoki-quinityn/commit/57e94177628ca03970542e0d8c505f7a82dbae93))
* prepare Quinityn for public contributions ([799b439](https://github.com/jatmn/yuoki-quinityn/commit/799b4398124764ea74833cd0f2f845f73181cbf3))
* prepare Quinityn for public contributions ([6ed1e48](https://github.com/jatmn/yuoki-quinityn/commit/6ed1e485f074047247b5651794f5d2f184edcf97))
* record public preview and active branch protection ([fe14fb4](https://github.com/jatmn/yuoki-quinityn/commit/fe14fb4f30100210d56f4bce7d5b77b972804826))
* record public preview and active branch protection ([709646d](https://github.com/jatmn/yuoki-quinityn/commit/709646dbebdb6ff85a4de36929e5844d45d97eae))
* reflect released Yuoki and Engines dependencies ([#17](https://github.com/jatmn/yuoki-quinityn/issues/17)) ([fa14fba](https://github.com/jatmn/yuoki-quinityn/commit/fa14fbaadc0a9dd1eefdb890d32d7017551af7df))
* restore Quinityn showcase and organize player guides ([#21](https://github.com/jatmn/yuoki-quinityn/issues/21)) ([8ba3e48](https://github.com/jatmn/yuoki-quinityn/commit/8ba3e4851d7b8afbd41b49e6ecc4b544898cf118))
* sync guide counts and the research validation row ([#61](https://github.com/jatmn/yuoki-quinityn/issues/61)) ([d893e80](https://github.com/jatmn/yuoki-quinityn/commit/d893e80238b4b7b4e751742c0dfa76134b1a8d61))


### CI

* add owner-only Pullfrog with ChatGPT subscription ([#12](https://github.com/jatmn/yuoki-quinityn/issues/12)) ([3be5580](https://github.com/jatmn/yuoki-quinityn/commit/3be55808903e820839cdd515c9ef8c79f036e327))
* **lua:** establish the repository-wide StyLua baseline ([#11](https://github.com/jatmn/yuoki-quinityn/issues/11)) ([aff1ff2](https://github.com/jatmn/yuoki-quinityn/commit/aff1ff2b3837e2277acc23d80a2a6e6d59eca731))
* match the shared Yuoki CI (Ruff, Luacheck/StyLua jobs, hardened dispatcher) ([#66](https://github.com/jatmn/yuoki-quinityn/issues/66)) ([e321e23](https://github.com/jatmn/yuoki-quinityn/commit/e321e23b0ecfd293822e7875d542ba569172acc5))
* **nightly:** publish only changed addons and keep the newest 14 ([#68](https://github.com/jatmn/yuoki-quinityn/issues/68)) ([8fa2ae8](https://github.com/jatmn/yuoki-quinityn/commit/8fa2ae80f7b4c63bc1fc5edc471deee4f9a8089e))
* **release:** prepare stable and nightly mod publication ([6c99a4c](https://github.com/jatmn/yuoki-quinityn/commit/6c99a4cf0310757c9734168f74a80adc525961bf))
* validate changed Lua, Python, workflow and package surfaces ([#10](https://github.com/jatmn/yuoki-quinityn/issues/10)) ([5288506](https://github.com/jatmn/yuoki-quinityn/commit/5288506b9fd7686ba45fb61f4ae1f6afe67a9df1))
