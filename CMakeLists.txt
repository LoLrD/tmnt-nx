cmake_minimum_required(VERSION 3.20)

project(tmnt_recomp C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

add_subdirectory(sdk ${CMAKE_BINARY_DIR}/xboxrecomp)

find_package(SDL2 REQUIRED)
find_package(PkgConfig REQUIRED)
pkg_check_modules(EPOXY REQUIRED epoxy)
find_package(Threads REQUIRED)

file(GLOB TMNT_GEN CONFIGURE_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/generated/gen/*.c)
set_source_files_properties(${TMNT_GEN} PROPERTIES COMPILE_OPTIONS "-O1;-w")

add_executable(tmnt_recomp
    src/main.c
    src/diagnostics_mac.c
    src/recomp_manual.c
    ${TMNT_GEN}
)

target_include_directories(tmnt_recomp PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/src
    ${CMAKE_CURRENT_SOURCE_DIR}/generated/gen
    ${CMAKE_CURRENT_SOURCE_DIR}/sdk/include
)

target_link_libraries(tmnt_recomp PRIVATE
    xboxrecomp
    SDL2::SDL2
    ${EPOXY_LINK_LIBRARIES}
    Threads::Threads
)
