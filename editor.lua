local dt = require "darktable"
local raw = os.getenv("DARKTABLE_EDITOR_RAW")
local version = tonumber(os.getenv("DARKTABLE_EDITOR_VERSION"))
local status = os.getenv("DARKTABLE_EDITOR_STATUS")
local event_id = "personal-editor-handoff"

local function report(message)
  local file = assert(io.open(status .. ".tmp", "w"))
  file:write(message, "\n")
  file:close()
  assert(os.rename(status .. ".tmp", status))
end

local function open_version()
  while not darktable_gui_safe do dt.control.sleep(100) end
  dt.database.import(raw)

  -- The launcher uses a fresh catalog and imports only this RAW and its duplicates.
  for _, image in ipairs(dt.database) do
    if image.duplicate_index == version then
      dt.register_event(event_id, "darkroom-image-loaded", function(_, clean, loaded)
        dt.destroy_event(event_id, "darkroom-image-loaded")
        if clean and loaded.id == image.id then
          report("ready")
        else
          report("darktable did not load the selected version in Darkroom")
        end
      end)
      dt.gui.selection({ image })
      dt.gui.current_view(dt.gui.views.darkroom)
      return
    end
  end
  error("darktable did not import duplicate version " .. version)
end

local ok, message = pcall(open_version)
if not ok then report(message) end
