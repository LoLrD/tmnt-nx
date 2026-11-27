#include <cstdio>

#include "kernel/memory.h"

int main() {
    if (!mem::Init()) return 1;
    const uint32_t first = 0x00400000, second = first + mem::kPage;
    if (!mem::Commit(first, mem::kPage) || !mem::Commit(second, mem::kPage)) return 2;
    mem::Base()[first] = 0x5A;
    mem::Base()[second] = 0xA5;
    mem::Decommit(first, mem::kPage);
    if (mem::Base()[second] != 0xA5) return 3;
    if (!mem::Commit(first, mem::kPage) || mem::Base()[first] != 0) return 4;
    std::puts("ok");
    return 0;
}
