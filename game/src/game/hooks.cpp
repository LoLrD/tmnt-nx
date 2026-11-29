#include <mutex>

#include "xdk/hle.h"
#include "xdk/layout.h"

using namespace kernel;

namespace xapi {
std::mutex& PortsLock();
}

X86_EXTERN_FUNC(__imp__sub_001CDB6D);
X86_FUNC(sub_001CDB6D) {
    const uint32_t record = R32(ctx.esp + 4);
    std::lock_guard<std::mutex> lock(xapi::PortsLock());
    __imp__sub_001CDB6D(ctx, base);
    W32(record + XDK_XPP_Changed, ctx.eax);
    W32(record + XDK_XPP_Previous, 0);
    ctx.eax = 0;
}
