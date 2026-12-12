extern(C) uint loop_checksum(uint n, uint state) {
    uint checksum;
    foreach (uint i; 0 .. n) {
        state = (((state << 5) | (state >> 27)) ^ i) + 0x9e3779b9u;
        checksum ^= state;
    }
    return checksum;
}
extern(C) bool transaction_report(const(ubyte)* p, size_t n, long* t) {
    if (n % 11) return false;
    t[0..128] = 0;
    for (size_t i=0; i<n; i+=11) {
        int a=p[i]-48, b=p[i+1]-48, k=2*(10*a+b);
        if (a<0 || a>9 || b<0 || b>9 || k>=128 || p[i+2]!=9 || p[i+10]!=10 ||
            (p[i+3]!=43 && p[i+3]!=45)) return false;
        long v=0;
        foreach (j; 4..10) {
            int d=p[i+j]-48;
            if (d<0 || d>9) return false;
            v=10*v+d;
        }
        t[k]++;
        t[k+1] += p[i+3]==45 ? -v : v;
    }
    return true;
}
