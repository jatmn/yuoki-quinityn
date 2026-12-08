-- filename, filenames, or stripes. Width and size are optional so machine layers
-- without them still count. Pass require_dimensions when the walk can meet
-- sounds, which also have a filename.
local function sprite_layer(value, require_dimensions)
  if type(value) ~= "table" then
    return false
  end
  if not (value.filename or value.filenames or value.stripes) then
    return false
  end
  if require_dimensions and not (value.width or value.size) then
    return false
  end
  return true
end

return sprite_layer
