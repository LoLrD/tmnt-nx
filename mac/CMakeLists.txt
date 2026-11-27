cmake_minimum_required(VERSION 3.25)
project(tmnt_mac LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

get_filename_component(ROOT ${CMAKE_CURRENT_SOURCE_DIR}/.. ABSOLUTE)
set(GENERATED ${ROOT}/game/generated/game CACHE PATH "recompiled code")

file(GLOB GENERATED_SOURCES ${GENERATED}/x86_recomp.*.cpp)
list(APPEND GENERATED_SOURCES ${GENERATED}/x86_func_mapping.cpp)

add_library(tmnt_generated_check OBJECT ${GENERATED_SOURCES})
target_include_directories(tmnt_generated_check PRIVATE ${ROOT}/sdk/runtime ${GENERATED} ${ROOT}/sdk/harness/compat)
target_compile_options(tmnt_generated_check PRIVATE -O1 -w -fno-strict-aliasing -fsigned-char -ffp-contract=off)
