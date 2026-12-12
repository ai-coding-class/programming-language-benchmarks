package main

import (
	"fmt"
	"os"
	"strconv"
	"time"
)

func sieve(n int) (int, int64, int) {
	flags := make([]byte, n+1)
	for p := 2; p*p <= n; p++ {
		if flags[p] != 0 {
			continue
		}
		for k := p * p; k <= n; k += p {
			flags[k] = 1
		}
	}
	count, total, last := 0, int64(0), 0
	for k := 2; k <= n; k++ {
		if flags[k] != 0 {
			continue
		}
		count++
		total += int64(k)
		last = k
	}
	return count, total, last
}

func main() {
	n, err := strconv.Atoi(os.Args[1])
	if err != nil {
		panic(err)
	}
	calls, err := strconv.Atoi(os.Args[2])
	if err != nil {
		panic(err)
	}
	for i := 0; i < calls; i++ {
		start := time.Now()
		count, total, last := sieve(n)
		fmt.Println(time.Since(start).Nanoseconds(), count, total, last)
	}
}
