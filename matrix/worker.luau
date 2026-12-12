-- The standalone Luau CLI has no filesystem API. A generated module supplies bytes.
local args = {...}
local loop = args[1]=="loop"
local n = tonumber(args[2])
local seed = tonumber(args[3])
local data = if loop then "" else require("./" .. args[2])
local function kernel(count, state)
    local checksum = 0
    for i=0,count-1 do
        state = (bit32.bxor(bit32.lrotate(state,5),i) + 0x9e3779b9) % 4294967296
        checksum = bit32.bxor(checksum,state)
    end
    return checksum
end
local function report(p)
    local t=table.create(128,0)
    for i=1,#p,11 do
        local a,b,tab,sign=string.byte(p,i,i+3)
        a,b=a-48,b-48
        local k=1+2*(10*a+b)
        assert(a>=0 and a<=9 and b>=0 and b<=9 and k<=127 and tab==9 and
               (sign==43 or sign==45) and string.byte(p,i+10)==10)
        local v=0
        for j=i+4,i+9 do
            local d=string.byte(p,j)-48
            assert(d>=0 and d<=9)
            v=v*10+d
        end
        t[k]+=1
        t[k+1]+=if sign==45 then -v else v
    end
    return t
end
for sample=1,tonumber(args[#args]) do
    local start=os.clock()
    local result=if loop then kernel(n,seed) else report(data)
    local elapsed=os.clock()-start
    print(string.format("%.0f",elapsed*1e9),if loop then result else table.concat(result," "))
end
