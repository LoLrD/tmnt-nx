#include <string>

#include "app/app.h"
#include "audio/audio.h"
#include "core/log.h"

namespace app {

std::string SystemLanguage() { return "en"; }

void RequestPlayers(int count) { LOGR("players: the game asks for %d", count); }

}  // namespace app

namespace audio {

void StopOutput() {}

}  // namespace audio
