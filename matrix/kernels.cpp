#include <bit>
#include <cstdint>
#include <cstddef>
#include <algorithm>
extern "C" {
#include "../kernels.h"
}

uint32_t loop_checksum(uint32_t n, uint32_t state) {
    uint32_t checksum = 0;
    for (uint32_t i = 0; i < n; ++i) {
        state = (std::rotl(state, 5) ^ i) + 0x9e3779b9u;
        checksum ^= state;
    }
    return checksum;
}

bool transaction_report(const unsigned char* p, size_t length, bucket* totals) {
    if (length % ROW_BYTES) return false;
    std::fill_n(totals, CATEGORY_COUNT, bucket{});
    for (size_t i = 0; i < length; i += ROW_BYTES) {
        const auto r = p + i;
        unsigned a = r[0] - '0', b = r[1] - '0', id = 10*a+b;
        if (a>9 || b>9 || id>=64 || r[2]!=9 || r[10]!=10 || (r[3]!='+' && r[3]!='-')) return false;
        int value = 0;
        for (int j = 4; j < 10; ++j) {
            unsigned d = r[j]-'0';
            if (d>9) return false;
            value = 10*value+d;
        }
        ++totals[id].count;
        totals[id].cents += r[3]=='-' ? -value : value;
    }
    return true;
}
