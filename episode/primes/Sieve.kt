fun sieve(n: Int): LongArray {
    val flags = ByteArray(n + 1)
    var p = 2
    while (p * p <= n) {
        if (flags[p].toInt() == 0) {
            for (k in p * p..n step p) flags[k] = 1
        }
        p++
    }
    var count = 0L
    var sum = 0L
    var last = 0L
    for (k in 2..n) {
        if (flags[k].toInt() != 0) continue
        count++
        sum += k
        last = k.toLong()
    }
    return longArrayOf(count, sum, last)
}

fun main(args: Array<String>) {
    val n = args[0].toInt()
    repeat(args[1].toInt()) {
        val start = System.nanoTime()
        val answer = sieve(n)
        val ns = System.nanoTime() - start
        println(ns.toString() + " " + answer.joinToString(" "))
    }
}
