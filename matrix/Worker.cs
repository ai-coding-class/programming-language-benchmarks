using System;
using System.IO;
using System.Diagnostics;
using System.Numerics;

static long Loop(uint n, uint state) {
    uint checksum=0;
    for(uint i=0;i<n;i++) {
        state=unchecked((BitOperations.RotateLeft(state,5)^i)+0x9e3779b9u);
        checksum^=state;
    }
    return checksum;
}
static long[] Report(byte[] p) {
    var t=new long[128];
    for(int i=0;i<p.Length;i+=11) {
        int a=p[i]-48,b=p[i+1]-48,k=2*(10*a+b);
        if(a<0 || a>9 || b<0 || b>9 || k>=128 || p[i+2]!=9 || p[i+10]!=10 ||
           (p[i+3]!=43 && p[i+3]!=45)) throw new FormatException();
        int v=0;
        for(int j=4;j<10;j++) {
            int d=p[i+j]-48;
            if(d<0 || d>9) throw new FormatException();
            v=10*v+d;
        }
        t[k]++;
        t[k+1]+=p[i+3]==45 ? -v : v;
    }
    return t;
}
bool isLoop=args[0]=="loop";
uint n=isLoop?uint.Parse(args[1]):0,seed=isLoop?uint.Parse(args[2]):0;
var data=isLoop?Array.Empty<byte>():File.ReadAllBytes(args[1]);
int samples=int.Parse(args[^1]);
for(int i=0;i<samples;i++) {
    long start=Stopwatch.GetTimestamp();
    long[] result=isLoop?new long[]{Loop(n,seed)}:Report(data);
    long elapsed=Stopwatch.GetTimestamp()-start;
    Console.WriteLine((long)(elapsed*(1e9/Stopwatch.Frequency))+" "+string.Join(" ",result));
}
