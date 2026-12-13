local function icons(name)
  local item = data.raw.item[name]
    or data.raw.tool[name]
    or data.raw.armor[name]
    or data.raw.ammo[name]
    or data.raw.module[name]
    or data.raw["repair-tool"][name]
  assert(item, "Missing research icon item: " .. name)
  return item.icons and table.deepcopy(item.icons) or { { icon = item.icon, icon_size = item.icon_size or 64 } }
end
local function unlock(name)
  return { type = "unlock-recipe", recipe = name }
end
local discovery = table.deepcopy(data.raw.technology["planet-discovery-vulcanus"])
discovery.name = "planet-discovery-quinityn"
discovery.icon = nil
discovery.icon_size = nil
discovery.icons = table.deepcopy(data.raw.planet.quinityn.icons)
discovery.effects = {
  { type = "unlock-space-location", space_location = "quinityn", use_icon_overlay_constant = true },
  { type = "unlock-travel-to-space-platforms", modifier = true },
}
local planet_name = data.raw.planet.quinityn.localised_name
discovery.localised_name = { "technology-name.planet-discovery-quinityn", planet_name }
discovery.localised_description = { "technology-description.planet-discovery-quinityn", planet_name }
local landing = {
  type = "technology",
  name = "quinityn-arrival",
  localised_name = { "technology-name.quinityn-arrival", planet_name },
  localised_description = { "technology-description.quinityn-arrival", planet_name },
  icons = icons("quinityn-salvage"),
  prerequisites = { "planet-discovery-quinityn" },
  effects = {},
  research_trigger = { type = "scripted", trigger_description = { "quinityn.land-to-unlock", planet_name } },
  order = "y-a",
  essential = true,
}
for _, name in ipairs({ "hand-sort", "iron", "copper", "carbon", "stone", "timber", "burner-separator", "water" }) do
  table.insert(landing.effects, unlock("quinityn-" .. name))
end
data:extend({ discovery, landing })
-- These surveys record physical force-member arrivals independently of Cimota.
-- Planet discovery alone, resource stock and remote viewing are not visit proof.
for _, planet in ipairs({ "vulcanus", "fulgora" }) do
  data:extend({
    {
      type = "technology",
      name = "quinityn-arrival-" .. planet,
      icon = data.raw.planet[planet].icon,
      icon_size = data.raw.planet[planet].icon_size or 64,
      prerequisites = { "planet-discovery-" .. planet },
      effects = {},
      research_trigger = { type = "scripted", trigger_description = { "quinityn.land-on-" .. planet } },
      order = "y-a-" .. planet,
    },
  })
end
data:extend({
  {
    type = "technology",
    name = "quinityn-surplus",
    icons = icons("stone"),
    prerequisites = { "quinityn-arrival" },
    effects = {
      unlock("quinityn-stone-to-uc"),
      unlock("quinityn-wood-to-uc"),
      unlock("quinityn-uc-to-coal"),
      unlock("quinityn-uc-to-iron"),
      unlock("quinityn-uc-to-copper"),
    },
    research_trigger = { type = "craft-item", item = "quinityn-burner-separator", count = 1 },
    order = "y-a2",
  },
})
-- A single shared foundation followed by focused industrial disciplines.
local stages = {
  {
    "materials",
    { "arrival" },
    nil,
    "y-crusher",
    { type = "craft-item", item = "quinityn-burner-separator", count = 1 },
  },
  { "power", { "industrial-science", "basic-factory", "fuel-processing" }, 60, "y-notfall-generator-s2" },
  { "cimota", { "power" }, 100, "y-atomic-constructor" },
  { "engines", { "cimota" }, 120, "y-sfe" },
  { "refining", { "engines", "advanced-components" }, 150, "y_catalyst_bp" },
  { "agriculture", { "refining" }, 180, "ye_farm" },
  { "logistics", { "advanced-components" }, 100, "y-inserter-fast" },
  { "defense", { "power", "washing", "slag-materials" }, 100, "y_turret_gun1f12" },
  {
    "quantum",
    { "crystal-processing", "energy-storage", "high-flow-storage", "archaeology", "unicomp-compression" },
    250,
    "y-atomic-quantum-composer",
  },
  { "trade", { "quantum-power", "reputation", "packaging" }, 300, "y-stargate" },
  { "mastery", { "trade", "maintenance", "reactors", "infusion" }, 500, "y_trade_ultimate" },
  { "orbital", { "quantum" }, 200, "rocket-silo" },
}
for _, tier in ipairs(require("prototypes.research-tiers")) do
  stages[#stages + 1] = {
    tier.name,
    tier.prerequisites,
    tier.count,
    tier.icon,
    tier.trigger,
    science = tier.science,
    time = tier.time,
    science_prerequisites = tier.science_prerequisites,
  }
end
for i, s in ipairs(stages) do
  local science = { { "automation-science-pack", 1 }, { "logistic-science-pack", 1 }, { "quinityn-research-data", 1 } }
  for _, pack in ipairs(s.science or {}) do
    science[#science + 1] = { pack, 1 }
  end
  local prerequisites = {}
  for _, parent in ipairs(s[2]) do
    prerequisites[#prerequisites + 1] = "quinityn-" .. parent
  end
  for _, parent in ipairs(s.science_prerequisites or {}) do
    prerequisites[#prerequisites + 1] = parent
  end
  data:extend({
    {
      type = "technology",
      name = "quinityn-" .. s[1],
      -- Keep the same tier-specific text as the guide. Factorio strips trailing levels from implicit keys.
      localised_name = { "technology-name.quinityn-" .. s[1] },
      localised_description = { "technology-description.quinityn-" .. s[1] },
      icons = icons(s[4]),
      effects = {},
      prerequisites = prerequisites,
      research_trigger = s[5],
      unit = not s[5] and { count = s[3], time = s.time or 20, ingredients = science } or nil,
      order = "y-" .. string.format("%02d", i),
    },
  })
end
table.insert(data.raw.technology["quinityn-industrial-science"].effects, unlock("quinityn-research-data"))
table.insert(data.raw.technology["quinityn-industrial-science"].effects, unlock("quinityn-technic-sign"))
data:extend({
  {
    type = "technology",
    name = "quinityn-oil-processing",
    icon = "__base__/graphics/technology/oil-processing.png",
    icon_size = 256,
    prerequisites = { "quinityn-cimota", "oil-gathering" },
    research_trigger = { type = "craft-fluid", fluid = "crude-oil", amount = 80 },
    effects = { { type = "nothing", effect_description = { "quinityn.oil-processing-effect" } } },
  },
})
local orbital = data.raw.technology["quinityn-orbital"]
table.insert(orbital.prerequisites, "rocket-silo")
table.insert(orbital.effects, unlock("quinityn-low-density-structure"))
table.insert(orbital.effects, unlock("quinityn-processing-unit"))
for _, definition in ipairs({
  {
    name = "quinityn-mining-productivity",
    icon = "y-mining-drill-e2",
    effect = { type = "mining-drill-productivity-bonus", modifier = 0.1 },
  },
  {
    name = "quinityn-plasma-damage",
    icon = "y_ammo_plasma",
    effect = { type = "ammo-damage", ammo_category = "plasma", modifier = 0.1 },
  },
}) do
  data:extend({
    {
      type = "technology",
      name = definition.name,
      icons = icons(definition.icon),
      max_level = "infinite",
      upgrade = true,
      prerequisites = {
        "quinityn-mastery",
        "quinityn-orbital",
        "production-science-pack",
        "utility-science-pack",
        "space-science-pack",
      },
      effects = { definition.effect },
      unit = {
        count_formula = "1000*1.5^(L-1)",
        time = 60,
        ingredients = {
          { "automation-science-pack", 1 },
          { "logistic-science-pack", 1 },
          { "chemical-science-pack", 1 },
          { "production-science-pack", 1 },
          { "utility-science-pack", 1 },
          { "space-science-pack", 1 },
          { "quinityn-research-data", 2 },
        },
      },
      order = "y-z-" .. definition.name,
    },
  })
end
data:extend({
  {
    type = "technology",
    name = "quinityn-foundation",
    icon = "__space-age__/graphics/technology/foundation.png",
    icon_size = 256,
    prerequisites = { "quinityn-refining" },
    effects = { unlock("quinityn-foundation") },
    unit = {
      count = 200,
      time = 30,
      ingredients = {
        { "automation-science-pack", 1 },
        { "logistic-science-pack", 1 },
        { "quinityn-research-data", 1 },
      },
    },
    order = "y-06a",
  },
})
