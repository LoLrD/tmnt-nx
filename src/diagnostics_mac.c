#define _XOPEN_SOURCE 700
#define _DARWIN_C_SOURCE

#include <dlfcn.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ucontext.h>
#include <unistd.h>

#include "recomp_types.h"

extern RECOMP_TLS uint32_t g_esp;
extern ptrdiff_t g_xbox_mem_offset;
extern uint32_t g_xbox_code_lo;
extern uint32_t g_xbox_code_hi;
extern volatile uint32_t g_icall_trace[16];
extern volatile uint32_t g_icall_trace_idx;
extern int xbox_PosixMmioFault(void *ucv, uintptr_t fault);

static const int FATAL_SIGNALS[] = { SIGSEGV, SIGBUS, SIGILL, SIGFPE, SIGABRT };

static uintptr_t host_pc(void *ucv)
{
    ucontext_t *uc = ucv;
#if defined(__aarch64__)
    return (uintptr_t)uc->uc_mcontext->__ss.__pc;
#else
    return (uintptr_t)uc->uc_mcontext->__ss.__rip;
#endif
}

static void print_host_pc(uintptr_t pc)
{
    Dl_info info;
    if (dladdr((void *)pc, &info) && info.dli_sname)
        fprintf(stderr, "  host pc 0x%016lX in %s+0x%lX\n", (unsigned long)pc, info.dli_sname,
                (unsigned long)(pc - (uintptr_t)info.dli_saddr));
    else
        fprintf(stderr, "  host pc 0x%016lX\n", (unsigned long)pc);
}

static void print_guest_stack(void)
{
    fprintf(stderr, "  guest esp 0x%08X\n", g_esp);
    if (!g_xbox_mem_offset || !g_esp)
        return;
    const uint32_t *sp = (const uint32_t *)((uintptr_t)g_xbox_mem_offset + g_esp);
    int shown = 0;
    fprintf(stderr, "  guest return addresses:\n");
    for (int i = 0; i < 256 && shown < 24; i++) {
        uint32_t value = sp[i];
        if (value > g_xbox_code_lo && value < g_xbox_code_hi) {
            fprintf(stderr, "    [esp+%-4d] 0x%08X\n", i * 4, value);
            shown++;
        }
    }
    if (!shown)
        fprintf(stderr, "    (none in range)\n");
}

static void print_icall_trace(void)
{
    fprintf(stderr, "  recent ICALL targets:");
    for (uint32_t k = 0; k < 16; k++)
        fprintf(stderr, " %08X", g_icall_trace[(g_icall_trace_idx + k) & 15]);
    fprintf(stderr, "\n");
}

static void fatal_handler(int sig, siginfo_t *si, void *ucv)
{
    if ((sig == SIGSEGV || sig == SIGBUS) && xbox_PosixMmioFault(ucv, (uintptr_t)si->si_addr))
        return;
    fprintf(stderr, "\n[TMNT] fatal signal %d (%s) at address %p\n", sig, strsignal(sig), si->si_addr);
    print_host_pc(host_pc(ucv));
    print_guest_stack();
    print_icall_trace();
    fflush(stderr);
    _Exit(128 + sig);
}

void tmnt_install_thread_diagnostics(void)
{
    size_t size = 1u << 16;
    stack_t ss = { .ss_sp = malloc(size), .ss_size = size, .ss_flags = 0 };
    sigaltstack(&ss, NULL);
}

void tmnt_install_diagnostics(void)
{
    tmnt_install_thread_diagnostics();
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = fatal_handler;
    sa.sa_flags = SA_SIGINFO | SA_ONSTACK;
    sigemptyset(&sa.sa_mask);
    for (size_t i = 0; i < sizeof(FATAL_SIGNALS) / sizeof(FATAL_SIGNALS[0]); i++)
        sigaction(FATAL_SIGNALS[i], &sa, NULL);
}
