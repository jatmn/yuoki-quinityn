-- Engines' overhaul hides the basic recipe. Keep it as the first research tier.
data.raw.recipe["y-rmvpol"].hidden = false
data.raw.recipe["y-rmvpol"].disabled = nil
-- Filters capture six ash per ten-second cycle after washing, versus one per
-- two seconds unfiltered, and remove twice as much pollution while running.
data.raw.recipe["j-airfilter_dirty"].energy_required = 10
data.raw.recipe["j-airfilter_dirty"].emissions_multiplier = 2
-- Neutralization needs two independent fluid inputs and outputs. Yuoki's
-- washers have only one of each; the chemical plant can run the actual recipe.
data.raw.recipe["ye_neutralisatzion"].categories = { "chemistry" }
-- Both dependencies publish their item names in their color tables. Names and
-- crafting groups alone can also match unrelated items from other mods.
local yuoki_items = data.raw["mod-data"]["yuoki-item-colors"].data.items
local engine_items = data.raw["mod-data"]["yi-engines-item-colors"].data.items
for kind in pairs(defines.prototypes.item) do
  for name, item in pairs(data.raw[kind] or {}) do
    if yuoki_items[name] or engine_items[name] then
      item.default_import_location = "quinityn"
    end
  end
end
-- Factorio generates filled barrels separately from the upstream items.
for _, fluid in ipairs({
  "y-con_water",
  "y-liquid-uc2",
  "y-mechanical-force",
  "y_emulsion",
  "y_hydrogen",
  "y_richemulsion",
  "y_syngas_raw",
  "ye_blood",
  "ye_cornoil",
  "ye_liquid_quantrinum",
  "ye_slurry",
  "ye_steam",
  "yie_refrigerant",
}) do
  local barrel = data.raw.item[fluid .. "-barrel"]
  if barrel then
    barrel.default_import_location = "quinityn"
  end
end

local stages = require("prototypes.recipe-stages")
local owned = {}
local names = {}
for name, r in pairs(data.raw.recipe) do
  if stages.owned(r) then
    owned[name] = true
    table.insert(names, name)
  end
end
table.sort(names)
-- Remember existing progress gates (notably Space Age resource conversions).
local existing = {}
for name, tech in pairs(data.raw.technology) do
  if not name:match("^quinityn%-") then
    local keep = {}
    for _, effect in pairs(tech.effects or {}) do
      if effect.type == "unlock-recipe" and owned[effect.recipe] then
        existing[effect.recipe] = existing[effect.recipe] or {}
        table.insert(existing[effect.recipe], name)
      else
        table.insert(keep, effect)
      end
    end
    tech.effects = keep
  end
end
for _, name in ipairs(names) do
  local r = data.raw.recipe[name]
  r.enabled = false
  local tech = "quinityn-" .. stages.stage(r)
  local old = existing[name]
  if name == "y-heavyoil2uc" and not settings.startup["yuoki-uc-heavyoil"].value then
    -- Respect the upstream opt-out even after researching Cimota.
  elseif r.hidden and name:match("^y[-_]inserter") and data.raw.inserter[name] then
    -- Compatibility settings may hide redundant variants. Do not unlock them.
    -- Matching the entity excludes generated, hidden recycling recipes.
  elseif old and #old > 0 then
    -- Preserve an OR between alternative old unlocks with one bridge per old technology.
    table.sort(old)
    for _, prerequisite in ipairs(old) do
      local bridge = "quinityn-bridge-" .. stages.stage(r) .. "-" .. prerequisite
      if not data.raw.technology[bridge] then
        data:extend({
          {
            type = "technology",
            name = bridge,
            localised_name = { "technology-name." .. tech },
            icons = table.deepcopy(data.raw.technology[tech].icons),
            prerequisites = { tech, prerequisite },
            research_trigger = { type = "scripted", trigger_description = { "quinityn.bridge" } },
            effects = {},
            hidden = true,
          },
        })
      end
      table.insert(data.raw.technology[bridge].effects, { type = "unlock-recipe", recipe = name })
    end
  else
    table.insert(data.raw.technology[tech].effects, { type = "unlock-recipe", recipe = name })
  end
end
-- Publish a deterministic audit to the Factorio log without maintaining a second recipe list.
log("Quinityn gated " .. #names .. " Yuoki / Engines recipes")
-- Native Nauvis placement is supplied by Yuoki: Quinityn is its source world in this addon.
-- Restrict only the two Yuoki ores, leaving other planets' terrain untouched.
for name, planet in pairs(data.raw.planet) do
  if name ~= "quinityn" and planet.map_gen_settings then
    local mg = planet.map_gen_settings
    for _, ore in ipairs({ "y-res1", "y-res2" }) do
      if mg.autoplace_controls then
        mg.autoplace_controls[ore] = nil
      end
      local entities = mg.autoplace_settings and mg.autoplace_settings.entity
      if entities and entities.settings then
        entities.settings[ore] = nil
      end
      -- Do not advertise a disabled slider. Explicitly suppress probability too,
      -- including surfaces whose entity placement uses default settings.
      mg.property_expression_names = mg.property_expression_names or {}
      mg.property_expression_names["entity:" .. ore .. ":probability"] = "0"
    end
    for _, rock in ipairs({ "quinityn-big-rock", "quinityn-huge-rock" }) do
      local entities = mg.autoplace_settings and mg.autoplace_settings.entity
      if entities and entities.settings then
        entities.settings[rock] = nil
      end
      mg.property_expression_names["entity:" .. rock .. ":probability"] = "0"
    end
  end
end
-- Match all normal foundation destinations, then add the unicomp sea exclusively.
local foundation = data.raw.item["quinityn-foundation"]
foundation.place_as_tile = table.deepcopy(data.raw.item.foundation.place_as_tile)
foundation.place_as_tile.result = "quinityn-foundation"
table.insert(foundation.place_as_tile.tile_condition, "quinityn-unicomp-sea")
