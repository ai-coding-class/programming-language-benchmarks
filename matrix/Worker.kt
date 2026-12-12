import java.io.File
fun loop(n:Int, seed:Int):Long {
    var state=seed
    var checksum=0
    for (i in 0 until n) {
        state=(Integer.rotateLeft(state,5) xor i)+0x9e3779b9.toInt()
        checksum=checksum xor state
    }
    return checksum.toLong() and 0xffffffffL
}
fun report(p:ByteArray):LongArray {
    val t=LongArray(128)
    for(i in p.indices step 11) {
        val a=p[i]-48
        val b=p[i+1]-48
        val k=2*(10*a+b)
        require(a in 0..9 && b in 0..9 && k<128 && p[i+2].toInt()==9 &&
                p[i+10].toInt()==10 && (p[i+3].toInt()==43 || p[i+3].toInt()==45))
        var v=0
        for(j in 4..9) {
            val d=p[i+j]-48
            require(d in 0..9)
            v=v*10+d
        }
        t[k]++
        t[k+1]=t[k+1]+(if(p[i+3].toInt()==45) -v else v)
    }
    return t
}
fun main(args:Array<String>){
    val isLoop=args[0]=="loop"
    val n=if(isLoop) args[1].toInt() else 0
    val seed=if(isLoop) args[2].toLong().toInt() else 0
    val data=if(isLoop) byteArrayOf() else File(args[1]).readBytes()
    repeat(args.last().toInt()) {
        val start=System.nanoTime()
        val result=if(isLoop) longArrayOf(loop(n,seed)) else report(data)
        val elapsed=System.nanoTime()-start
        println(elapsed.toString()+" "+result.joinToString(" "))
    }
}
