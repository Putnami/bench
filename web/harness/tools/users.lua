-- A GET whose uid cookie goes through users 1 to N in turn (N: the key users=, default 1000), so that
-- after the warm-up every user's page is in the cache: a part B user page measured as cache hits.
dofile("/w/common.lua")
local users, n = 1000, 0

function route_init(o)
  users = tonumber(o.users or "1000")
end

function request()
  n = n + 1
  wrk.headers["Cookie"] = "uid=" .. ((n % users) + 1)
  return wrk.format()
end
