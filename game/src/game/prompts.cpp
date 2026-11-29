#include "game/prompts.h"

#include <iterator>

#include "game/prompts_data.h"
#include "kernel/read_patch.h"

namespace game {

void InstallPrompts() { kernel::SetReadPatches(kPrompts, std::size(kPrompts)); }

}  // namespace game
