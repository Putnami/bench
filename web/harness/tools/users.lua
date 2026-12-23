-- A GET whose uid cookie goes through users 1 to N (the key users=, default 1000), the threads interleaved:
-- thread k of T (the key threads=, which measure.py sets to wrk's -t) sends users k, k + T, k + 2T..., so
-- together they request every user in turn. measure.py requests each user's page once before the warm-up,
-- so the warm-up and the window load a filled cache: a part B user page measured as cache hits. With
-- users=1, every request is user 1's: the control page of one user.
dofile("/w/common.lua")
local users, threads, n = 1000, 1, 0
function route_init(o)
  users = tonumber(o.users or "1000")
  threads = tonumber(o.threads or "1")
end
function request()
  wrk.headers["Cookie"] = "uid=" .. (((n * threads + thread_id - 1) % users) + 1)
  n = n + 1
  return wrk.format()
end
