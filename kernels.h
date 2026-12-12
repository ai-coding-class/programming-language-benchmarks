#ifndef LANGUAGE_BENCHMARK_KERNELS_H
#define LANGUAGE_BENCHMARK_KERNELS_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum { CATEGORY_COUNT = 64, ROW_BYTES = 11 };

struct bucket {
    uint64_t count;
    int64_t cents;
};

uint32_t loop_checksum(uint32_t steps, uint32_t seed);
bool transaction_report(const unsigned char *data, size_t length,
                        struct bucket totals[CATEGORY_COUNT]);

#endif
