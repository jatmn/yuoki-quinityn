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
-- Filled barrels are generated after those item tables, so the tables do not name
-- them. The tables themselves are built from icon paths (each dependency's
-- tools/item_colors.py). A fluid belongs to Yuoki or Engines when one of its
-- icon layers is served from that mod. Name prefixes and crafting groups are
-- not ownership: another mod can use either without publishing the fluid.
local function dependency_icon(icon)
  return type(icon) == "string" and (icon:sub(1, 10) == "__Yuoki__/" or icon:sub(1, 15) == "__yi_engines__/")
end
local function dependency_fluid(fluid)
  if not fluid then
    return false
  end
  if dependency_icon(fluid.icon) then
    return true
  end
  for _, layer in pairs(fluid.icons or {}) do
    if dependency_icon(layer.icon) then
      return true
    end
  end
  return false
end
local function part(entry)
  if entry.name then
    return entry.type or "item", entry.name
  end
  return entry.type or "item", entry[1]
end
for _, recipe in pairs(data.raw.recipe) do
  -- Base names the fill recipe after the filled barrel, puts it in this subgroup,
  -- and consumes one empty barrel. Another recipe in the subgroup is not a barrel.
  if recipe.subgroup == "fill-barrel" then
    local fluid_name
    local fluids = 0
    local item_ingredients = 0
    local empty_barrels = 0
    for _, ingredient in pairs(recipe.ingredients or {}) do
      local kind, name = part(ingredient)
      if kind == "fluid" then
        fluids = fluids + 1
        fluid_name = name
      elseif kind == "item" then
        item_ingredients = item_ingredients + 1
        if name == "barrel" then
          empty_barrels = empty_barrels + 1
        end
      end
    end
    if
      fluids == 1
      and item_ingredients == 1
      and empty_barrels == 1
      and dependency_fluid(data.raw.fluid[fluid_name])
    then
      local barrel_name
      local items = 0
      for _, result in pairs(recipe.results or {}) do
        local kind, name = part(result)
        if kind == "item" then
          items = items + 1
          barrel_name = name
        end
      end
      -- The generated item is named "<fluid>-barrel" and placed in subgroup "barrel".
      local barrel = items == 1 and barrel_name == fluid_name .. "-barrel" and data.raw.item[barrel_name]
      if barrel and barrel.subgroup == "barrel" then
        barrel.default_import_location = "quinityn"
      end
    end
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
-- Normal foundations omit Aquilo's ocean and brash ice. Only Durotal can cover unicomp.
local foundation = data.raw.item["quinityn-foundation"]
foundation.place_as_tile = table.deepcopy(data.raw.item.foundation.place_as_tile)
foundation.place_as_tile.result = "quinityn-foundation"
for _, tile in ipairs({ "quinityn-unicomp-sea", "ammoniacal-ocean", "ammoniacal-ocean-2", "brash-ice" }) do
  table.insert(foundation.place_as_tile.tile_condition, tile)
end
