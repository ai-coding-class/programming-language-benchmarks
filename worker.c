#define _POSIX_C_SOURCE 200809L
#include "kernels.h"

#include <errno.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

enum { MAX_SAMPLES = 32 };

static uint32_t read_number(const char *text) {
    char *end;
    errno = 0;
    unsigned long value = strtoul(text, &end, 10);
    if (text[0] < '0' || text[0] > '9' || errno || *end || value > UINT32_MAX) {
        fprintf(stderr, "Expected an unsigned 32-bit integer\n");
        exit(EXIT_FAILURE);
    }
    return (uint32_t)value;
}

static uint64_t now_ns(void) {
    struct timespec now;
    if (clock_gettime(CLOCK_MONOTONIC, &now) != 0) {
        perror("clock_gettime");
        exit(EXIT_FAILURE);
    }
    return (uint64_t)now.tv_sec * 1000000000 + (uint64_t)now.tv_nsec;
}

static unsigned char *load_fixture(const char *path, size_t *length) {
    FILE *file = fopen(path, "rb");
    if (!file) {
        return NULL;
    }
    long bytes = fseek(file, 0, SEEK_END) == 0 ? ftell(file) : -1;
    if (bytes < 0 || fseek(file, 0, SEEK_SET) != 0) {
        fclose(file);
        return NULL;
    }
    *length = (size_t)bytes;
    unsigned char *data = malloc(*length ? *length : 1);
    if (data && fread(data, 1, *length, file) != *length) {
        free(data);
        data = NULL;
    }
    fclose(file);
    return data;
}

int main(int argc, char **argv) {
    bool loop = argc == 5 && strcmp(argv[1], "loop") == 0;
    bool report = argc == 4 && strcmp(argv[1], "report") == 0;
    if (!loop && !report) {
        fprintf(stderr, "Usage: worker loop STEPS SEED SAMPLES | report TSV SAMPLES\n");
        return EXIT_FAILURE;
    }
    uint32_t sample_count = read_number(argv[argc - 1]);
    if (sample_count < 1 || sample_count > MAX_SAMPLES) {
        fprintf(stderr, "Sample count must be between 1 and %d\n", MAX_SAMPLES);
        return EXIT_FAILURE;
    }

    uint32_t steps = loop ? read_number(argv[2]) : 0;
    uint32_t seed = loop ? read_number(argv[3]) : 0;
    size_t length = 0;
    unsigned char *data = report ? load_fixture(argv[2], &length) : NULL;
    if (report && !data) {
        fprintf(stderr, "Could not load transaction fixture\n");
        return EXIT_FAILURE;
    }

    uint64_t durations[MAX_SAMPLES];
    uint32_t checksums[MAX_SAMPLES];
    struct bucket totals[MAX_SAMPLES][CATEGORY_COUNT];
    for (uint32_t sample = 0; sample < sample_count; sample++) {
        bool valid = true;
        uint64_t start = now_ns();
        if (loop) {
            checksums[sample] = loop_checksum(steps, seed);
        } else {
            valid = transaction_report(data, length, totals[sample]);
        }
        durations[sample] = now_ns() - start;
        if (!valid) {
            fprintf(stderr, "Invalid transaction fixture\n");
            free(data);
            return EXIT_FAILURE;
        }
    }

    for (uint32_t sample = 0; sample < sample_count; sample++) {
        printf("[%" PRIu64 ",", durations[sample]);
        if (loop) {
            printf("%" PRIu32 "]\n", checksums[sample]);
        } else {
            printf("[");
            for (size_t bucket = 0; bucket < CATEGORY_COUNT; bucket++) {
                printf("%s[%" PRIu64 ",%" PRId64 "]", bucket ? "," : "",
                       totals[sample][bucket].count, totals[sample][bucket].cents);
            }
            printf("]]\n");
        }
    }
    free(data);
    return EXIT_SUCCESS;
}
