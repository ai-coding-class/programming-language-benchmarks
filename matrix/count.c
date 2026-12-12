#include <stdint.h>
// Control for the "the compiler can just count" question.
uint32_t count(uint32_t n, uint32_t seed) {
    for (uint32_t i = 0; i < n; ++i) seed += 1;
    return seed;
}
