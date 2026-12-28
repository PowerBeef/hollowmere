# SPDX-License-Identifier: MIT
# The accurate harness: harness.cc and the core library of NanoBoyAdvance,
# without its window, its sound output or its settings. `make harness-nba`
# runs this with NBA = the emulator's fetched sources.
cmake_minimum_required(VERSION 3.16)
project(harness_nba LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

file(GLOB_RECURSE CORE CONFIGURE_DEPENDS ${NBA}/src/nba/src/*.cc)
if(NOT CORE)
  message(FATAL_ERROR "no NanoBoyAdvance sources at '${NBA}'")
endif()
set(ATOM ${NBA}/thirdparty/atom-1.0.1)
add_executable(harness harness.cc ${CORE} ${ATOM}/common/src/panic.cc ${ATOM}/logger/src/logger.cc)
target_include_directories(harness PRIVATE ${NBA}/src/nba/include ${NBA}/src/nba/src ${NBA}/thirdparty/fmt-12.1.0/include
                           ${ATOM}/common/include ${ATOM}/logger/include)
target_compile_definitions(harness PRIVATE FMT_HEADER_ONLY NBA_VERSION="${NBA_VERSION}")
# (the emulator's own warnings are not ours to fix)
set_source_files_properties(harness.cc PROPERTIES COMPILE_OPTIONS "-Wall;-Wextra")
