// Independent arithmetic reference for the pilot recurrence. No benchmarking.
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

int main(void) {
    const uint64_t modulus = UINT64_C(4294967296);
    const uint64_t divisor = UINT64_C(134217728);
    uint64_t value = UINT64_C(305419896);
    uint64_t checksum = 0;
    for (uint64_t i = 0; i < UINT64_C(1000000000); ++i) {
        uint64_t high = value / divisor;
        uint64_t low = value % divisor;
        uint64_t rotated = low * 32 + high;
        value = ((rotated ^ i) + UINT64_C(2654435769)) % modulus;
        checksum ^= value;
        if (i == 999999 || i == 9999999 || i == 99999999 || i == 999999999)
            printf("%" PRIu64 " %" PRIu64 "\n", i + 1, checksum);
    }
}
