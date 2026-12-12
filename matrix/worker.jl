function loop(n, state)
    checksum = UInt32(0)
    for i in 0:n-1
        state = (bitrotate(state,5) ⊻ UInt32(i)) + 0x9e3779b9
        checksum ⊻= state
    end
    checksum
end
function report(p)
    t = zeros(Int64,128)
    for i in 1:11:length(p)
        a,b = Int(p[i])-48,Int(p[i+1])-48
        k = 1+2*(10*a+b)
        @assert 0<=a<=9 && 0<=b<=9 && k<=127 && p[i+2]==9 && p[i+10]==10 && p[i+3] in (43,45)
        v = 0
        for j in i+4:i+9
            d = Int(p[j])-48
            @assert 0<=d<=9
            v = v*10+d
        end
        t[k]+=1
        t[k+1]+=p[i+3]==45 ? -v : v
    end
    t
end
function main(args)
    isloop = args[1]=="loop"
    n,seed = isloop ? (parse(Int,args[2]),parse(UInt32,args[3])) : (0,UInt32(0))
    data = isloop ? UInt8[] : read(args[2])
    for i in 1:parse(Int,args[end])
        start=time_ns()
        result=isloop ? [loop(n,seed)] : report(data)
        elapsed=time_ns()-start
        println(elapsed," ",join(result," "))
    end
end
main(ARGS)
