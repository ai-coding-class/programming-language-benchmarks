-- Same source for Lua 5.4 and LuaJIT. Compare these table-backed variants separately.
local function sieve(n)
  local flags = {}
  for i=0,n do flags[i] = false end
  local p=2
  while p*p <= n do
    if not flags[p] then
      for k=p*p,n,p do flags[k]=true end
    end
    p=p+1
  end
  local count,total,last=0,0,0
  for k=2,n do
    if not flags[k] then
      count=count+1
      total=total+k
      last=k
    end
  end
  return count,total,last
end

local now = assert(package.loadlib("./clock.so", "monotonic_ns"))
local limit = tonumber(arg[1])
for i=1,tonumber(arg[2]) do
  local start = now()
  local count,total,last = sieve(limit)
  local elapsed = now()-start
  print(string.format("%.0f %.0f %.0f %.0f",elapsed,count,total,last))
end
