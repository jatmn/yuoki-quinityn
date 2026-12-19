local progression = require("__yuoki-quinityn__/scripts/progression")
local cases = { "vulcanus", "fulgora", "neither" }

script.on_init(function()
  for _, via in ipairs(cases) do
    local force = game.create_force("route-" .. via)
    force.technologies["planet-discovery-quinityn"].researched = true
    if via ~= "neither" then
      force.technologies["planet-discovery-" .. via].researched = true
    end
    local ship = force.create_space_platform({ planet = "nauvis", starter_pack = "space-platform-starter-pack" })
    assert(ship.apply_starter_pack(true))
    ship.schedule = { current = 1, records = { { station = "quinityn" }, { station = "nauvis" } } }
    ship.paused = true
    ship.space_connection = "nauvis-quinityn"
    ship.distance = 0.375
    storage[via] = ship
  end
  log("ROUTE MIGRATION SETUP")
end)

script.on_nth_tick(1, function()
  for i, via in ipairs(cases) do
    local force = game.forces["route-" .. via]
    local ship = storage[via]
    assert(ship.hub.valid and ship.paused and ship.schedule.records[1].station == "quinityn")
    assert(force.technologies["planet-discovery-quinityn"].researched)
    for _, planet in ipairs({ "vulcanus", "fulgora" }) do
      assert(force.technologies["planet-discovery-" .. planet].researched == (planet == via))
    end
    if via == "neither" then
      assert(ship.space_location.name == "nauvis")
    else
      assert(ship.space_connection.name == via .. "-quinityn" and ship.distance == 0.375)
    end
    -- Headless has no players. Simulate a queued notice at login, including
    -- forces that discovered a way home while this player was disconnected.
    local messages = {}
    local player = {
      index = i,
      force = force,
      print = function(message)
        table.insert(messages, message)
      end,
    }
    storage.quinityn_route_notices = { [i] = true }
    progression.notify_route_change(player)
    progression.notify_route_change(player)
    assert(#messages == (via == "neither" and 1 or 0))
    if messages[1] then
      assert(messages[1][1] == "quinityn.route-change")
    end
  end
  log("ROUTE MIGRATION PASSED")
end)
