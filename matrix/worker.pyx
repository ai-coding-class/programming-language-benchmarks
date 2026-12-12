# cython: language_level=3
from libc.stdint cimport uint32_t, int64_t
from time import perf_counter_ns
from pathlib import Path
import sys

cdef uint32_t kernel(uint32_t n, uint32_t state):
    cdef uint32_t i, checksum=0, increment=0x9e3779b9
    for i in range(n):
        state=(((state<<5)|(state>>27))^i)+increment
        checksum ^= state
    return checksum

cdef list report(const unsigned char[:] p):
    cdef int64_t t[128]
    cdef Py_ssize_t i,j
    cdef int a,b,k,d,v
    if len(p)%11: raise ValueError("size")
    for k in range(128): t[k]=0
    for i in range(0,len(p),11):
        a=p[i]-48
        b=p[i+1]-48
        k=2*(10*a+b)
        if a<0 or a>9 or b<0 or b>9 or k>=128 or p[i+2]!=9 or p[i+10]!=10 or (p[i+3]!=43 and p[i+3]!=45):
            raise ValueError("row")
        v=0
        for j in range(4,10):
            d=p[i+j]-48
            if d<0 or d>9: raise ValueError("digit")
            v=v*10+d
        t[k]+=1
        t[k+1]+= -v if p[i+3]==45 else v
    return [t[k] for k in range(128)]

def main():
    isloop=sys.argv[1]=='loop'
    if isloop: n,seed=map(int,sys.argv[2:4])
    else: data=Path(sys.argv[2]).read_bytes()
    for _ in range(int(sys.argv[-1])):
        start=perf_counter_ns()
        value=[kernel(n,seed)] if isloop else report(data)
        elapsed=perf_counter_ns()-start
        print(elapsed,*value)
