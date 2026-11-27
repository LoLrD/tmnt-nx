#include <pthread.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <xbox/xboxrecomp.h>

#include "recomp_types.h"

#define TMNT_ENTRY_POINT 0x000F9CB7u
#define TMNT_GAME_STACK (16u * 1024u * 1024u)

extern RECOMP_TLS uint32_t g_esp;
extern ptrdiff_t g_xbox_mem_offset;
extern void xbe_entry_point(void);
extern int recomp_dispatch_init(void);
extern void xbox_path_init(const char *game_dir, const char *save_dir);
extern void tmnt_install_diagnostics(void);
extern void tmnt_install_thread_diagnostics(void);

typedef struct GameArguments {
    const char *game_dir;
    const char *save_dir;
    int result;
} GameArguments;

static void *load_file(const char *path, size_t *size)
{
    FILE *file = fopen(path, "rb");
    if (!file) {
        perror(path);
        return NULL;
    }
    fseek(file, 0, SEEK_END);
    long length = ftell(file);
    rewind(file);
    void *data = length > 0 ? malloc((size_t)length) : NULL;
    if (!data || fread(data, 1, (size_t)length, file) != (size_t)length) {
        fprintf(stderr, "[TMNT] cannot read %s\n", path);
        free(data);
        fclose(file);
        return NULL;
    }
    fclose(file);
    *size = (size_t)length;
    return data;
}

static int game_main(const char *game_dir, const char *save_dir)
{
    char xbe_path[4096];
    if (snprintf(xbe_path, sizeof(xbe_path), "%s/default.xbe", game_dir) >= (int)sizeof(xbe_path))
        return 1;
    fprintf(stderr, "[TMNT] macOS bootstrap; entry 0x%08X, game %s, saves %s\n",
            TMNT_ENTRY_POINT, game_dir, save_dir);
    size_t xbe_size = 0;
    void *xbe_data = load_file(xbe_path, &xbe_size);
    if (!xbe_data)
        return 1;
    if (!xbox_MemoryLayoutInit(xbe_data, xbe_size)) {
        fprintf(stderr, "[TMNT] xbox_MemoryLayoutInit failed\n");
        free(xbe_data);
        return 1;
    }
    free(xbe_data);
    g_xbox_mem_offset = xbox_GetMemoryOffset();
    xbox_kernel_init();
    xbox_path_init(game_dir, save_dir);
    xbox_kernel_bridge_init();
    g_esp = XBOX_STACK_TOP;
    if (!recomp_dispatch_init())
        fprintf(stderr, "[TMNT] flat dispatch unavailable; using binary search\n");
    xbox_WatchdogStart();
    fprintf(stderr, "[TMNT] Entering guest, esp=%08X\n", g_esp);
    xbe_entry_point();
    fprintf(stderr, "[TMNT] Guest returned\n");
    xbox_kernel_shutdown();
    xbox_MemoryLayoutShutdown();
    return 0;
}

static int overflow_stack(int depth)
{
    volatile char frame[4096];
    frame[0] = (char)depth;
    return overflow_stack(depth + 1) + frame[0];
}

static void run_test_signal(void)
{
    const char *mode = getenv("TMNT_TEST_SIGNAL");
    if (!mode)
        return;
    if (strcmp(mode, "1") == 0)
        raise(SIGSEGV);
    if (strcmp(mode, "overflow") == 0)
        overflow_stack(0);
}

static void *game_thread(void *argument)
{
    tmnt_install_thread_diagnostics();
    run_test_signal();
    GameArguments *args = argument;
    args->result = game_main(args->game_dir, args->save_dir);
    return NULL;
}

int main(int argc, char **argv)
{
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
    tmnt_install_diagnostics();
    GameArguments args = { argc > 1 ? argv[1] : "game", argc > 2 ? argv[2] : "out/saves", 1 };
    pthread_attr_t attributes;
    pthread_t thread;
    if (pthread_attr_init(&attributes))
        return 1;
    int error = pthread_attr_setstacksize(&attributes, TMNT_GAME_STACK);
    if (!error)
        error = pthread_create(&thread, &attributes, game_thread, &args);
    pthread_attr_destroy(&attributes);
    if (error) {
        fprintf(stderr, "[TMNT] cannot start the game thread: %d\n", error);
        return 1;
    }
    pthread_join(thread, NULL);
    return args.result;
}
