cmake_minimum_required(VERSION 3.16)
project(dotprod_omp LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
# Release: -O3. Không dùng -march=native/-ffast-math mặc định (ảnh hưởng tái lập và thứ tự cộng);
# nếu dùng, ghi rõ trong docs/03_environment.md và docs/02_variants_accuracy.md.
set(CMAKE_CXX_FLAGS_RELEASE "-O3")

find_package(OpenMP REQUIRED)

# Sanitizer (chỉ để kiểm đúng/sai, KHÔNG dùng đo thời gian): -DSANITIZE=thread | address
set(SANITIZE "" CACHE STRING "thread | address | (rỗng = tắt)")

add_library(dotlib STATIC
  src/lib/dot_product.cpp
  src/lib/random_generator.cpp
  src/lib/reference.cpp
)
target_include_directories(dotlib PUBLIC src)
target_compile_options(dotlib PRIVATE -Wall -Wextra -Wpedantic)
target_link_libraries(dotlib PUBLIC OpenMP::OpenMP_CXX)

add_executable(dotprod src/main.cpp)
target_link_libraries(dotprod PRIVATE dotlib)
target_compile_options(dotprod PRIVATE -Wall -Wextra -Wpedantic)

add_executable(test_dotprod tests/test_dotprod.cpp)
target_link_libraries(test_dotprod PRIVATE dotlib)
target_compile_options(test_dotprod PRIVATE -Wall -Wextra -Wpedantic)

foreach(t dotlib dotprod test_dotprod)
  if(SANITIZE STREQUAL "thread")
    target_compile_options(${t} PRIVATE -fsanitize=thread -fno-omit-frame-pointer -g)
    target_link_options(${t} PRIVATE -fsanitize=thread)
  elseif(SANITIZE STREQUAL "address")
    target_compile_options(${t} PRIVATE -fsanitize=address,undefined -fno-omit-frame-pointer -g)
    target_link_options(${t} PRIVATE -fsanitize=address,undefined)
  elseif(NOT SANITIZE STREQUAL "")
    message(FATAL_ERROR "SANITIZE phải là thread hoặc address")
  endif()
endforeach()
