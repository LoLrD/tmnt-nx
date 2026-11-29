#include "game/prompts.h"

#include <algorithm>
#include <cstring>
#include <iterator>

#include "core/log.h"
#include "game/prompts_data.h"
#include "kernel/kernel.h"
#include "kernel/read_patch.h"

namespace game {

namespace {

bool Untouched(const LayoutMove& move) { return std::memcmp(kernel::g_base + move.address, move.was, sizeof(move.was)) == 0; }

}  // namespace

void InstallPrompts() { kernel::SetReadPatches(kPrompts, std::size(kPrompts)); }

void MoveLayout() {
    if (!std::all_of(std::begin(kLayout), std::end(kLayout), Untouched)) {
        LOGW("prompts: the controller screen layout is not the expected one, left as it is");
        return;
    }
    for (const LayoutMove& move : kLayout) std::memcpy(kernel::g_base + move.address, move.now, sizeof(move.now));
}

}  // namespace game
