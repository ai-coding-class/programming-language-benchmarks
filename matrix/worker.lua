-- Lua 5.4 uses integers. LuaJIT uses signed 32-bit bit operations.
local loop
if jit then
  local bit = require("bit")
  loop = function(n, state)
    local checksum = 0
    for i = 0, n-1 do
      state = bit.tobit(bit.bxor(bit.rol(state,5),i) + 0x9e3779b9)
      checksum = bit.bxor(checksum,state)
    end
    return checksum % 4294967296
  end
else
  -- Keep Lua 5.4 operator syntax out of LuaJIT's parser.
  loop = assert(load([[
    return function(n,state)
      local checksum = 0
      for i = 0, n-1 do
        state = ((((state << 5) | (state >> 27)) ~ i) + 0x9e3779b9) & 0xffffffff
        checksum = checksum ~ state
      end
      return checksum
    end
  ]]))()
end
local function report(p)
  local t = {}
  for k=1,128 do t[k]=0 end
  assert(#p%11==0)
  for i=1,#p,11 do
    local a,b,tab,sign=p:byte(i,i+3)
    a,b=a-48,b-48
    local k=1+2*(10*a+b)
    assert(a>=0 and a<=9 and b>=0 and b<=9 and k<=127 and tab==9 and
           (sign==43 or sign==45) and p:byte(i+10)==10)
    local v=0
    for j=i+4,i+9 do
      local d=p:byte(j)-48
      assert(d>=0 and d<=9)
      v=v*10+d
    end
    t[k]=t[k]+1
    t[k+1]=t[k+1]+(sign==45 and -v or v)
  end
  return t
end
local n,seed,p
if arg[1]=="loop" then n,seed=tonumber(arg[2]),tonumber(arg[3])
else
  local f=assert(io.open(arg[2],"rb"))
  p=f:read("*a")
  f:close()
end
local now = assert(package.loadlib("./clock.so","monotonic_ns"))
for i=1,tonumber(arg[#arg]) do
  local start=now()
  local result=n and loop(n,seed) or report(p)
  local elapsed=now()-start
  print(string.format("%.0f",elapsed),n and result or table.concat(result," "))
end
