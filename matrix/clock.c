// Both Lua interpreters expose lua_pushnumber using a double.
#include <time.h>
typedef struct lua_State lua_State;
extern void lua_pushnumber(lua_State *, double);
int monotonic_ns(lua_State *L) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) return 0;
    lua_pushnumber(L, ts.tv_sec * 1e9 + ts.tv_nsec);
    return 1;
}
