#include "game/prompts.h"

#include <algorithm>
#include <cstring>
#include <iterator>
#include <string>

#include "app/app.h"
#include "core/log.h"
#include "game/prompts_data.h"
#include "game/sideways.h"
#include "gpu/texture.h"
#include "kernel/kernel.h"
#include "kernel/read_patch.h"

namespace game {

namespace {

constexpr const char* kOtherPictures[] = {"de", "es", "fr", "it"};

bool English() {
    std::string code = app::Get().language;
    if (code.empty() || code == "auto") code = app::SystemLanguage();
    return std::none_of(std::begin(kOtherPictures), std::end(kOtherPictures), [&](const char* other) { return code == other; });
}

bool Untouched(const LayoutMove& move) { return std::memcmp(kernel::g_base + move.address, move.was, sizeof(move.was)) == 0; }

}  // namespace

void InstallPrompts() {
    kernel::SetReadPatches(kPrompts, std::size(kPrompts));
    gpu::SetTextureSwap(SwapPrompt);
}

void MoveLayout() {
    if (!English()) return;
    if (!std::all_of(std::begin(kLayout), std::end(kLayout), Untouched)) {
        LOGW("prompts: the controller screen layout is not the expected one, left as it is");
        return;
    }
    for (const LayoutMove& move : kLayout) std::memcpy(kernel::g_base + move.address, move.now, sizeof(move.now));
}

}  // namespace game
