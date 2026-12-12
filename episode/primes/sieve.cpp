#include <stdint.h>
extern "C" void sieve(uint32_t n, uint8_t *flags, uint64_t *out) {
    for (uint32_t p = 2; p * p <= n; ++p) {
        if (flags[p]) continue;
        for (uint32_t k = p * p; k <= n; k += p) flags[k] = 1;
    }
    uint64_t count = 0, sum = 0, last = 0;
    for (uint32_t k = 2; k <= n; ++k) {
        if (flags[k]) continue;
        ++count;
        sum += k;
        last = k;
    }
    out[0] = count;
    out[1] = sum;
    out[2] = last;
}
