#pragma once

#include <cstdint>

namespace game {

struct SidewaysPicture {
    uint32_t width, height, key;
    uint8_t sides;
    const uint8_t* indices;
    const uint32_t* palette;
};

}  // namespace game
