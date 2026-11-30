#include <cstdio>
#include <vector>

#include "core/input.h"
#include "game/sideways.h"
#include "gpu/texture.h"

namespace {

input::Pad Pad(bool connected, uint8_t sideways) {
    input::Pad pad;
    pad.connected = connected;
    pad.sideways = sideways;
    return pad;
}

void Poll(int port, input::Pad pad, int times) {
    for (int i = 0; i < times; i++) game::OnPad(port, pad);
}

bool Grip() {
    gpu::SetTextureVariant(0);
    Poll(0, Pad(true, 1), game::kSteadyPolls - 1);
    if (gpu::TextureVariant() != 0) return false;
    Poll(0, Pad(true, 1), 1);
    if (gpu::TextureVariant() != 1) return false;
    Poll(0, Pad(false, 0), 5);
    Poll(0, Pad(true, 0), 5);
    Poll(0, Pad(true, 1), 1);
    if (gpu::TextureVariant() != 1) return false;
    Poll(0, Pad(true, 2), game::kSteadyPolls);
    if (gpu::TextureVariant() != 2) return false;
    Poll(1, Pad(true, 1), 2 * game::kSteadyPolls);
    if (gpu::TextureVariant() != 2) return false;
    Poll(0, Pad(true, 0), game::kSteadyPolls);
    return gpu::TextureVariant() == 0;
}

bool Pictures() {
    const uint8_t texture[16] = {0, 1, 1, 2, 0, 1, 1, 2, 0, 1, 1, 2, 0, 1, 1, 2};
    const uint32_t key = game::HistogramKey(texture, sizeof texture);
    if (key != 0x418610CDu) return false;
    const uint8_t indices[16] = {};
    const uint32_t palette[1] = {0xFF102030u};
    const game::SidewaysPicture table[] = {{4, 4, key, 1, indices, palette}, {4, 4, key, 2, indices, palette}};
    if (game::FindPicture(table, 2, 4, 4, key, 1) != &table[0]) return false;
    if (game::FindPicture(table, 2, 4, 4, key, 2) != &table[1]) return false;
    if (game::FindPicture(table, 2, 4, 4, key ^ 1, 1) || game::FindPicture(table, 2, 8, 4, key, 1)) return false;
    return !game::FindPicture(table, 2, 4, 4, key, 0);
}

bool Swap() {
    gpu::TextureDesc d;
    d.format = 0x0B;
    d.width = d.height = 4;
    std::vector<uint8_t> bgra, other(16, 3);
    gpu::SetTextureVariant(1);
    return !game::SwapPrompt(d, other.data(), bgra) && bgra.empty();
}

}  // namespace

int main() {
    if (!Grip()) return 1;
    if (!Pictures()) return 2;
    if (!Swap()) return 3;
    std::puts("ok");
    return 0;
}
