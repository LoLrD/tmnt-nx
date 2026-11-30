#include "game/players.h"

#include <atomic>

#include "app/app.h"
#include "kernel/kernel.h"

namespace game {

namespace {

constexpr uint32_t kPads = 0x002B9810, kPadSize = 0x8C, kPorts = 4;
constexpr uint32_t kShown = 0x08, kMenu = 0x14, kMode = 0x54, kClosing = 0x6C, kReady = 0x74, kCursor = 0x0C;

std::atomic<uint32_t> g_polls{0};
std::atomic<uint32_t> g_pressed{0};
bool g_down = false;

uint32_t Connected() {
    uint32_t count = 0;
    for (uint32_t port = 0; port < kPorts; port++) count += kernel::R32(kPads + port * kPadSize) != 0;
    return count;
}

bool Active(uint32_t screen) {
    return !kernel::R32(screen + kClosing) && kernel::R32(screen + kShown) && kernel::R32(screen + kReady);
}

bool FreshPress() {
    const uint32_t pressed = g_pressed.exchange(0);
    return pressed && g_polls - pressed <= kFreshPolls;
}

}  // namespace

void NoteConfirm(bool down) {
    const uint32_t poll = ++g_polls;
    if (down && !g_down) g_pressed = poll;
    g_down = down;
}

bool WantsSecondPlayer(uint32_t screen) {
    if (!Active(screen) || !FreshPress() || Connected() >= 2) return false;
    return kernel::R32(kernel::R32(screen + kMenu) + kCursor) == (kernel::R32(screen + kMode) ? 0u : 1u);
}

void OnPlayersScreen(uint32_t screen) {
    if (WantsSecondPlayer(screen)) app::RequestPlayers(2);
}

}  // namespace game
