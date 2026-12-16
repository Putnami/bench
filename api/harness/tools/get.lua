-- GET /tasks/{id} on a random seeded id. Keys: ids=<file with one id per line>.
dofile("/w/common.lua")
local reqs = {}

function route_init(o)
  for id in io.lines(o.ids) do reqs[#reqs + 1] = wrk.format("GET", "/tasks/" .. id) end
  math.randomseed(1000 + thread_id)
end

function request()
  return reqs[math.random(#reqs)]
end
