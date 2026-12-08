cmake_minimum_required(VERSION 3.22.1)
project(kirby)

add_library(kirby SHARED native-lib.cpp)

find_library(log-lib log)

target_link_libraries(kirby ${log-lib})
