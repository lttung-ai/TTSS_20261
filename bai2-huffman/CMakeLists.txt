cmake_minimum_required(VERSION 3.16)
project(huffman_omp LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
# Release: -O3 (không dùng -march=native để dễ tái lập; nếu dùng, ghi rõ trong docs/04_environment.md)
set(CMAKE_CXX_FLAGS_RELEASE "-O3")

find_package(OpenMP REQUIRED)

# Sanitizer (chỉ để kiểm thử đúng/sai, KHÔNG dùng để đo thời gian): -DSANITIZE=thread | address
set(SANITIZE "" CACHE STRING "thread | address | (rỗng = tắt)")

add_executable(huffman
  src/main.cpp
  src/common/format.cpp
  src/common/canonical.cpp
  src/common/decode_table.cpp
  src/seq/seq_codec.cpp
  src/par/histogram.cpp
  src/par/offsets.cpp
  src/par/encode.cpp
  src/par/decode.cpp
  src/par/par_codec.cpp
)
include(CTest)
set(huffman_targets huffman)
if(BUILD_TESTING)
  add_executable(test_format tests/test_format.cpp src/common/format.cpp)
  add_executable(test_canonical tests/test_canonical.cpp src/common/canonical.cpp)
  add_executable(test_decode_table tests/test_decode_table.cpp src/common/decode_table.cpp src/common/canonical.cpp)
  add_executable(test_histogram tests/unit_histogram.cpp src/par/histogram.cpp src/common/canonical.cpp)
  add_executable(test_offsets tests/unit_offsets.cpp src/par/offsets.cpp)
  add_executable(test_encode tests/unit_encode.cpp src/par/encode.cpp src/par/offsets.cpp)
  add_executable(test_decode tests/unit_decode.cpp src/par/decode.cpp src/common/decode_table.cpp
    src/par/encode.cpp src/par/offsets.cpp)
  add_test(NAME T1_04_format COMMAND test_format)
  add_test(NAME T1_05_canonical COMMAND test_canonical)
  add_test(NAME T1_17_decode_table COMMAND test_decode_table)
  add_test(NAME Q08_histogram COMMAND test_histogram)
  add_test(NAME Q09_offsets COMMAND test_offsets)
  add_test(NAME T2_05_encode COMMAND test_encode)
  add_test(NAME T2_06_decode COMMAND test_decode)
  list(APPEND huffman_targets test_format test_canonical test_decode_table
    test_histogram test_offsets test_encode test_decode)
endif()

if(NOT SANITIZE STREQUAL "" AND NOT SANITIZE STREQUAL "thread" AND NOT SANITIZE STREQUAL "address")
  message(FATAL_ERROR "SANITIZE phải là thread hoặc address")
endif()
foreach(target IN LISTS huffman_targets)
  target_include_directories(${target} PRIVATE src)
  target_compile_options(${target} PRIVATE -Wall -Wextra -Wpedantic)
  target_link_libraries(${target} PRIVATE OpenMP::OpenMP_CXX)

  if(SANITIZE STREQUAL "thread")
    target_compile_options(${target} PRIVATE -fsanitize=thread -fno-omit-frame-pointer -g)
    target_link_options(${target} PRIVATE -fsanitize=thread)
  elseif(SANITIZE STREQUAL "address")
    target_compile_options(${target} PRIVATE -fsanitize=address,undefined -fno-omit-frame-pointer -g)
    target_link_options(${target} PRIVATE -fsanitize=address,undefined)
  endif()
endforeach()
