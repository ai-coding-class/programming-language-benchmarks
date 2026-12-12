#include "kernels.h"

#include <string.h>

uint32_t loop_checksum(uint32_t steps, uint32_t state) {
    uint32_t checksum = 0;
    for (uint32_t index = 0; index < steps; index++) {
        uint32_t rotated = (state << 5) | (state >> 27);
        state = (rotated ^ index) + UINT32_C(0x9e3779b9);
        checksum ^= state;
    }
    return checksum;
}

bool transaction_report(const unsigned char *data, size_t length,
                        struct bucket totals[CATEGORY_COUNT]) {
    memset(totals, 0, CATEGORY_COUNT * sizeof(*totals));
    if (length % ROW_BYTES != 0) {
        return false;
    }

    for (size_t offset = 0; offset < length; offset += ROW_BYTES) {
        const unsigned char *row = data + offset;
        int category = (row[0] - '0') * 10 + (row[1] - '0');
        if (row[0] < '0' || row[0] > '9' || row[1] < '0' || row[1] > '9' ||
            category >= CATEGORY_COUNT || row[2] != '\t' || row[10] != '\n' ||
            (row[3] != '+' && row[3] != '-')) {
            return false;
        }
        int cents = 0;
        for (size_t column = 4; column < 10; column++) {
            int digit = row[column] - '0';
            if (digit < 0 || digit > 9) {
                return false;
            }
            cents = cents * 10 + digit;
        }
        totals[category].count++;
        totals[category].cents += row[3] == '-' ? -cents : cents;
    }
    return true;
}
