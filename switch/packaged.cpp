#include <sys/stat.h>

#include <switch.h>

#include "host.h"

extern "C" char* fake_heap_start;
extern "C" char* fake_heap_end;

namespace {

constexpr char kMarker[] = "romfs:/tmnt-nx-package.txt";
constexpr u64 kSpare = 0x200000;
constexpr u64 kRecordingMemory = 0x6000000;
constexpr u64 kFallbackHeap = 0x2000000 * 16;

bool g_packaged = false;

}  // namespace

extern "C" void __libnx_initheap(void) {
    void* address = nullptr;
    u64 size = 0;
    if (envHasHeapOverride()) {
        address = envGetHeapOverrideAddr();
        size = envGetHeapOverrideSize();
    } else {
        u64 total = 0;
        u64 used = 0;
        svcGetInfo(&total, InfoType_TotalMemorySize, CUR_PROCESS_HANDLE, 0);
        svcGetInfo(&used, InfoType_UsedMemorySize, CUR_PROCESS_HANDLE, 0);
        if (total > used + kSpare) size = (total - used - kSpare) & ~u64(kSpare - 1);
        if (size == 0) size = kFallbackHeap;
        if (size > kRecordingMemory) size -= kRecordingMemory;
        if (R_FAILED(svcSetHeapSize(&address, size)))
            diagAbortWithResult(MAKERESULT(Module_Libnx, LibnxError_HeapAllocFailed));
    }
    fake_heap_start = static_cast<char*>(address);
    fake_heap_end = static_cast<char*>(address) + size;
}

extern "C" void userAppInit(void) {
    if (!envIsNso() || R_FAILED(romfsMountSelf("romfs"))) return;
    struct stat st;
    g_packaged = stat(kMarker, &st) == 0;
    if (!g_packaged) romfsUnmount("romfs");
}

namespace host {

bool Packaged() { return g_packaged; }

}  // namespace host
