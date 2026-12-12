package main

import (
	"fmt"
	"math/bits"
	"os"
	"strconv"
	"time"
)

func num(s string) uint32 {
	n, e := strconv.ParseUint(s, 10, 32)
	if e != nil {
		panic(e)
	}
	return uint32(n)
}
func loop(n, state uint32) uint32 {
	var checksum uint32
	for i := uint32(0); i < n; i++ {
		state = (bits.RotateLeft32(state, 5) ^ i) + 0x9e3779b9
		checksum ^= state
	}
	return checksum
}
func report(p []byte) [128]int64 {
	var t [128]int64
	for len(p) > 0 {
		a, b := int(p[0])-48, int(p[1])-48
		k := 2 * (10*a + b)
		if a < 0 || a > 9 || b < 0 || b > 9 || k >= 128 || p[2] != 9 || p[10] != 10 || (p[3] != 43 && p[3] != 45) {
			panic("row")
		}
		var v int64
		for _, c := range p[4:10] {
			if c < 48 || c > 57 {
				panic("digit")
			}
			v = v*10 + int64(c-48)
		}
		t[k]++
		if p[3] == 45 {
			v = -v
		}
		t[k+1] += v
		p = p[11:]
	}
	return t
}
func main() {
	args := os.Args[1:]
	repeats := num(args[len(args)-1])
	var data []byte
	var n, seed uint32
	if args[0] == "loop" {
		n, seed = num(args[1]), num(args[2])
	} else {
		var err error
		data, err = os.ReadFile(args[1])
		if err != nil {
			panic(err)
		}
	}
	for i := uint32(0); i < repeats; i++ {
		start := time.Now()
		if args[0] == "loop" {
			s := loop(n, seed)
			fmt.Println(time.Since(start).Nanoseconds(), s)
		} else {
			t := report(data)
			fmt.Print(time.Since(start).Nanoseconds())
			for _, v := range t {
				fmt.Print(" ", v)
			}
			fmt.Println()
		}
	}
}
