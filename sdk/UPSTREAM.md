# sdk — копия xboxrecomp

## База

- Репозиторий: https://github.com/sp00nznet/xboxrecomp
- Версия: v0.18.0 «Wrong Grain», коммит `37b61d5`, 2026-11-20.
- Скопировано без `.git`; лицензии и `NOTICE` сохранены (MIT, части из xemu — LGPL-2.1-or-later).

## Источник Switch-части и рендера OpenGL

- Репозиторий: https://github.com/FOTLabs/mkda-nx, коммит `d4ea815` (2026-10-20).
- Их копия SDK — снимок `55be5cf` (2026-10-19) поверх xboxrecomp v0.13.1 через ветку Buffy/Conker.
- Переносится на этапах 1–2: рендер `src/nv2a_gl`, доработки pushbuffer-исполнителя (`src/kernel/nv2a_queue.c` и связанные), ветки `__SWITCH__` в `src/platform/win32_compat.c`, `src/kernel/xbox_memory_layout.c`, `src/kernel/kernel_file.c`, `src/kernel/kernel_path.c`, `src/apu/apu_core.c`, `src/apu/apu_xaudio2.c`, `src/input/xinput_device.c`, ввод `src/input/xinput_nx.c`.

## Наши правки

Пока нет.
