-- Shared by get.lua and static.lua. Arguments after "--" are key=value pairs:
--   expect=<status>  pattern=<Lua pattern the body must match>  and the route's own keys.
-- Counts every status, checks the body of one answer in 100, and prints one BENCH line of JSON.
local threads = {}
local next_id = 0

function setup(thread)
  next_id = next_id + 1
  thread:set("thread_id", next_id)
  table.insert(threads, thread)
end

function init(args)
  opts = {}
  for i = 0, 32 do
    local a = args[i]
    if a then
      local k, v = string.match(a, "^(%w+)=(.*)$")
      if k then opts[k] = v end
    end
  end
  expect = tonumber(opts.expect)
  pattern = opts.pattern
  statuses, sampled, bad_shape, seen = {}, 0, 0, 0
  if route_init then route_init(opts) end
end

function response(status, headers, body)
  statuses[status] = (statuses[status] or 0) + 1
  seen = seen + 1
  if seen % 100 == 1 and status == expect then
    sampled = sampled + 1
    if not string.find(body or "", pattern) then bad_shape = bad_shape + 1 end
  end
end

function done(summary, latency, requests)
  local agg, bad, samp = {}, 0, 0
  for _, t in ipairs(threads) do
    for k, v in pairs(t:get("statuses")) do agg[k] = (agg[k] or 0) + v end
    bad = bad + t:get("bad_shape")
    samp = samp + t:get("sampled")
  end
  local parts = {}
  for k, v in pairs(agg) do parts[#parts + 1] = string.format('"%d":%d', k, v) end
  local e = summary.errors
  io.write(string.format(
    'BENCH {"requests":%d,"duration_us":%d,"bytes":%d,' ..
    '"errors":{"connect":%d,"read":%d,"write":%d,"status":%d,"timeout":%d},' ..
    '"statuses":{%s},"sampled":%d,"bad_shape":%d,' ..
    '"latency_us":{"p50":%d,"p90":%d,"p99":%d,"max":%d}}\n',
    summary.requests, summary.duration, summary.bytes,
    e.connect, e.read, e.write, e.status, e.timeout,
    table.concat(parts, ","), samp, bad,
    latency:percentile(50), latency:percentile(90), latency:percentile(99), latency.max))
end
