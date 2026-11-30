# Откуда взято дерево

| Проект | Коммит | Лицензия | Что взято |
|---|---|---|---|
| FurryLilManChild/Shadow-nx | `d22e70161e104b62d7399b5060bfeb93a515b921` (2026-11-19) | GPL-3 (`LICENSE`) | `sdk/` с их правками, `switch/` |
| TGP482/XboxXBE-Recomp | в составе `sdk/` Shadow-nx, версия `sdk/SDK_VERSION` | MIT (`SDK-LICENSE.txt`) | рекомпилятор, поиск функций XDK, рантайм, стенд без окна |
| Библиотеки `third_party/` | как в Shadow-nx | свои (`THIRD_PARTY.txt`, `LICENSES.txt`) | в git не лежат, копируются скриптом `tools/upstream.py` из справочного клона |

Справочный клон: `~/work/tmnt-nx-data/ref/Shadow-nx` на указанном коммите. `tools/upstream.py` проверяет коммит и копирует `third_party/`.

Цепочка происхождения самого Shadow-nx (sheroes-nx, brextreme-nx, street-nx, mvp-nx, BLACK-NX-PORT) описана в его `docs/upstream.md` в справочном клоне.

## Не взято

- `pc/` (хост Windows), `game/` (конфигурация и перехваты Shadow the Hedgehog), `tools/`, `docs/`, `CLAUDE.md`, `README.md`.
- `switch/icon.jpg`.
- `third_party/` в git.

## Наши правки в `sdk/` и `switch/`

- `sdk/xdk/5788/layout.toml` — собственная раскладка, каждое значение доказано инструкцией нашего XBE (`tests/test_layout_evidence.py`).
- `sdk/xdk/5788/signatures.toml` — подписан по нашему XBE из `game/config/game.toml` (`tools/sign.py`); повторный поиск находит те же адреса (`tests/test_signatures.py`).
- `sdk/runtime/kernel/memory.cpp` — ветки `__APPLE__`: общая память через `shm_open` (на Маке нет `memfd_create`); `Commit` расширяет диапазон до системной страницы 16 КБ; `Decommit` возвращает системе и закрывает системную страницу, когда на ней не осталось занятых гостевых, а иначе обнуляет освобождённые гостевые страницы.
- `sdk/runtime/kernel/threads.cpp` — ветка `__APPLE__`: `pthread_setname_np` на Маке принимает одно имя.
- `sdk/harness/reference_renderer.cpp` — `FindImage` берёт цвета текстур P8 из палитры стадии (`D3DDevice_SetPalette`), как это делают рендеры D3D12 и deko; раньше палитра не передавалась и индекс шёл яркостью без прозрачности.
- `switch/CMakeLists.txt` — опция `TMNT_VULKAN` (по умолчанию выключена): без неё в сборку не входят `vulkan.cpp`, `imgui_impl_vulkan.cpp` и статическая линковка NVK; рендер один — deko3d.
- `switch/deko_only.cpp` — наш файл: `gpu::CreateBackend` и `gpu::WaitGpuFrame` для сборки без Vulkan-рендера (в исходном дереве они живут в `vulkan.cpp`).
- `switch/main.cpp`, `switch/game_files.cpp`, `switch/menu.cpp` — папка на карте `sdmc:/switch/tmnt`, имя игры в сообщениях и меню, идентификатор образа `4B4E001B` из сертификата нашего XBE (с идентификатором исходного дерева хост не принял бы игру).
- `switch/CMakeLists.txt` — NACP: имя `TMNT (Xbox recomp)`, версия `0.1.0`; имена целей сборки оставлены как в исходном дереве.
- `sdk/runtime/xdk/xapi.cpp` — `xapi::PortsLock()` отдаёт замок портов перехвату `XGetDevices` в `game/src/game/hooks.cpp`.
- `switch/game_files.cpp` — образ принимается по идентификатору и SHA-1 нашего XBE (в исходном дереве — только по идентификатору).
- `sdk/runtime/kernel/threads.cpp` — `ApplyPriority`: всё ниже обычного (включая −16) на Switch ложится в `0x3B`, как обычный: значения выше `0x3B` система отклоняет, и поток оставался бы на прежнем приоритете.
- `switch/main.cpp` — ротация журналов сдвигает `tmnt.N.log` (в исходном дереве — `shadow.N.log`, и каждый запуск затирал наш журнал).
- `switch/main.cpp` — раскладка по буквам включена по умолчанию (`g_buttons_by_name = true`), ключ в настройках переименован в `buttons_by_letter`: сохранённый старой сборкой `buttons_by_name = false` не читается: подсказки игры перерисованы под буквы Joy-Con.
- `sdk/runtime/kernel/read_patch.h`, `sdk/runtime/kernel/read_patch.cpp` — наши файлы: таблица подмен, накладываемых на прочитанное из файла (целиком покрытая чтением подмена с совпавшим FNV-1a исходных байт); `sdk/runtime/kernel/files.cpp` зовёт `ApplyReadPatches` в `Transfer` после чтения.
- `switch/deko.cpp` — обратная запись цели рендера в память игры (`SyncLocked`, `RecordLate`) пропускается, если цель не использовалась дольше 8 кадров (как `TargetStale` в `sdk/runtime/gpu/d3d12.cpp`) или её поверхность у игры не 32-битная: игра рисует в поверхность 256×256 R5G6B5, освобождает её и занимает адрес текстурами P8, а запись 256×256×4 байт затирала соседние буферы вершин — модели оставались одним контуром. По той же причине `BindTexture` берёт цель рендера вместо текстуры только при совпадении размера и разрядности: иначе текстура P8 по адресу бывшей цели рисовалась серой.
- `sdk/runtime/gpu/texture.cpp` — `DecodeLevel`: 32-битные текстуры в порядке Мортона (A8R8G8B8, X8R8G8B8) перекладываются целыми пикселями, без разбора формата на каждый пиксель; кадр ролика Sofdec — такая текстура 1024×512, и на консоли её загрузка занимала около 14 мс на кадр ролика (ролики шли 34–38 к/с).
- `sdk/runtime/xdk/d3d8.cpp` — `D3DDevice_BlockUntilVerticalBlank` ждёт до 16 мс от своего прошлого вызова, а не всегда 16 мс: цикл ролика вызывает и его, и `Swap`, который на консоли сам ждёт развёртку, и шёл в половину частоты экрана с неровным шагом (по профилю основной поток спал 56 % времени).
- `switch/menu.cpp` — «Reset to defaults» возвращает раскладку по буквам (`kByName`), как умолчание порта; в исходном дереве — по положению, и подсказки на экране начинали врать.
- `switch/deko.cpp` — `EnsureTarget` переиспользует цель по адресу только при той же разрядности пикселей поверхности, иначе создаёт заново.
- `sdk/runtime/kernel/files.cpp` — в сборке без подробного журнала каждая запись игры в файл пишется строкой `write` (игра пишет только сохранения), чтобы по журналу консоли было видно, сохранилась ли игра.
- `switch/input.cpp`, `switch/shadow-settings.toml` — описание раскладки под умолчание по буквам и ключ `buttons_by_letter`.
- `sdk/harness/pad_script.cpp` — второй игрок на стенде: `PLAYERS=2` подключает порт 1, кнопки с приставкой `2:` в сценарии нажимаются на нём.
- `sdk/runtime/core/input.h` — поле `Pad::sideways`: одиночный Joy-Con боком (1 левый, 2 правый), по нему игра выбирает подсказки.
- `switch/input.cpp` — `ReadSingle` сообщает сторону Joy-Con, лицевые кнопки кладёт по местам кнопок Switch (справа — Xbox A, снизу — B, сверху — X, слева — Y) и раскладывает плечи и торец по действиям TMNT: SL — левый курок (рывок), SR — белая (спецприём), L/R на торце — правый курок (удары в воздухе), ZL/ZR — чёрная (смена сюрикена).
- `sdk/harness/pad_script.cpp` — кнопки `SW`/`SWR`: первый игрок держит левый или правый Joy-Con боком.
- `sdk/runtime/gpu/texture.h`, `sdk/runtime/gpu/texture.cpp` — подмена текстур игрой: `DecodeLevel` для уровня 0 сначала спрашивает зарегистрированную игрой функцию (`SetTextureSwap`); `TextureVariant` — какой набор картинок игра хочет сейчас.
- `switch/deko.cpp`, `switch/vulkan.cpp`, `sdk/harness/reference_renderer.cpp` — вариант картинок входит в подпись (ключ) переведённой текстуры: смена варианта видна на следующем кадре.
- `sdk/runtime/app/app.h`, `switch/main.cpp` — `app::RequestPlayers`: игра ждёт второго игрока, на Switch открывается системный экран контроллеров.
- `switch/input.cpp`, `switch/menu.cpp` — `ShowControllers` принимает наименьшее число игроков (меню порта — 1, игра — 2).
- `switch/menu.cpp`, `switch/input.cpp` — меню порта открывается и с одиночного Joy-Con боком («+» или «−» вместе с нажатием стика) и вторым игроком; на Joy-Con боком в меню ходит стик, подтверждает нижняя кнопка, назад — правая (`PortButtons`).
- `switch/input.cpp` — первый игрок всегда подключён: снятие Joy-Con с консоли и деление пары не останавливают игру на её экране «подключите контроллер»; `ConnectedPads` — сколько контроллеров после системного экрана.
- `mac/host.cpp`, `sdk/runtime/app/app.h` — `app::RequestPlayers` возвращает число контроллеров после экрана.
