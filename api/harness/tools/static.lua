-- One fixed request. Keys: method=<verb>, body=<file sent as a JSON body> (optional).
dofile("/w/common.lua")

function route_init(o)
  wrk.method = o.method or "GET"
  if o.body and o.body ~= "" then
    local f = assert(io.open(o.body, "rb"))
    wrk.body = f:read("*a")
    f:close()
    wrk.headers["Content-Type"] = "application/json"
  end
end
