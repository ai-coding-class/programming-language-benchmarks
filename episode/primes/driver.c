#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Each native implementation marks its own flags and returns count, sum, last.
extern void sieve(uint32_t n, uint8_t *flags, uint64_t *out);

static uint64_t clock_ns(void) {
    struct timespec now;
    if (clock_gettime(CLOCK_MONOTONIC, &now)) exit(1);
    return (uint64_t)now.tv_sec * 1000000000 + now.tv_nsec;
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    char *end;
    unsigned long n = strtoul(argv[1], &end, 10);
    if (*end || end == argv[1] || n > 1000000) return 2;
    unsigned long calls = strtoul(argv[2], &end, 10);
    if (*end || !calls || calls > 5) return 2;
    for (unsigned long i = 0; i < calls; i++) {
        uint64_t out[3] = {0};
        uint64_t start = clock_ns();
        uint8_t *flags = calloc(n + 1, 1);
        if (!flags) return 1;
        sieve(n, flags, out);
        free(flags);
        uint64_t elapsed = clock_ns() - start;
        printf("%" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n",
               elapsed, out[0], out[1], out[2]);
    }
}
