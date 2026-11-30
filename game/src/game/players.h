#pragma once

#include <cstdint>

namespace game {

constexpr uint32_t kFreshPolls = 4;

void NoteConfirm(bool down);
bool WantsSecondPlayer(uint32_t screen);
void OnPlayersScreen(uint32_t screen);

}  // namespace game
