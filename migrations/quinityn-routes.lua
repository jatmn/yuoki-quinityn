-- luacheck: read globals game
-- luacheck: globals storage
-- The JSON migration keeps in-flight platforms on the shorter replacement
-- route. Use the other route if that is the only one this force can travel.
for _, force in pairs(game.forces) do
  local tech = force.technologies
  if not tech["planet-discovery-vulcanus"].researched then
    local fulgora = tech["planet-discovery-fulgora"].researched
    for _, platform in pairs(force.platforms) do
      if platform.space_connection and platform.space_connection.name == "vulcanus-quinityn" then
        if fulgora then
          local distance = platform.distance
          platform.space_connection = "fulgora-quinityn"
          platform.distance = distance
        else
          -- Avoid leaving a platform on a route with an undiscovered endpoint.
          platform.space_location = "nauvis"
        end
      end
    end
    if not fulgora and tech["planet-discovery-quinityn"].researched then
      for _, player in pairs(force.players) do
        storage.quinityn_route_notices = storage.quinityn_route_notices or {}
        storage.quinityn_route_notices[player.index] = true
      end
    end
  end
end
