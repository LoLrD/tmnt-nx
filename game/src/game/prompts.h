#pragma once

#include <cstdint>

namespace game {

struct LayoutMove {
    uint32_t address;
    int32_t was[4];
    int32_t now[4];
};

void InstallPrompts();
void MoveLayout();

}  // namespace game
