cmake_minimum_required(VERSION 3.20)
project(JacobiRoots CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# GMP and MPFR (CLion's bundled MinGW ships both; on Linux install libgmp-dev and libmpfr-dev).
# Also search the compiler's own install prefix, e.g. <CLion>/bin/mingw/{include,lib}.
get_filename_component(COMPILER_BIN_DIR "${CMAKE_CXX_COMPILER}" DIRECTORY)
get_filename_component(COMPILER_PREFIX "${COMPILER_BIN_DIR}" DIRECTORY)
list(APPEND CMAKE_PREFIX_PATH "${COMPILER_PREFIX}")
if(MINGW)
    set(CMAKE_FIND_LIBRARY_SUFFIXES .a .dll.a)   # prefer static GMP/MPFR: no extra DLLs next to the exe
endif()
find_path(GMP_INCLUDE_DIR gmp.h)
find_path(MPFR_INCLUDE_DIR mpfr.h)
find_library(GMP_LIBRARY gmp)
find_library(MPFR_LIBRARY mpfr)
foreach(var GMP_INCLUDE_DIR MPFR_INCLUDE_DIR GMP_LIBRARY MPFR_LIBRARY)
    if(NOT ${var})
        message(FATAL_ERROR "${var} not found. Build with CLion's bundled MinGW toolchain (it includes GMP and MPFR), "
                            "install libgmp-dev and libmpfr-dev, or add a GMP/MPFR installation to CMAKE_PREFIX_PATH.")
    endif()
endforeach()

add_executable(JacobiRoots main.cpp)
target_include_directories(JacobiRoots PRIVATE ${MPFR_INCLUDE_DIR} ${GMP_INCLUDE_DIR})
target_link_libraries(JacobiRoots PRIVATE ${MPFR_LIBRARY} ${GMP_LIBRARY})   # mpfr before gmp

if(MINGW)
    # Manifest: UTF-8 process code page, so arguments such as -o file names reach the program intact.
    enable_language(RC)
    target_sources(JacobiRoots PRIVATE JacobiRoots.rc)

    # Bake the GCC runtimes into the exe and keep the one remaining runtime DLL next to it (restored by
    # every build), so the program also runs outside CLion (plain terminal, Explorer).
    target_link_options(JacobiRoots PRIVATE -static-libgcc -static-libstdc++)
    set(WINPTHREAD_DLL "${COMPILER_BIN_DIR}/libwinpthread-1.dll")
    if(EXISTS "${WINPTHREAD_DLL}")
        get_property(MULTI_CONFIG GLOBAL PROPERTY GENERATOR_IS_MULTI_CONFIG)
        if(MULTI_CONFIG)
            set(EXE_DIR "${CMAKE_CURRENT_BINARY_DIR}/$<CONFIG>")
        else()
            set(EXE_DIR "${CMAKE_CURRENT_BINARY_DIR}")
        endif()
        add_custom_command(OUTPUT "${EXE_DIR}/libwinpthread-1.dll"
            COMMAND ${CMAKE_COMMAND} -E make_directory "${EXE_DIR}"
            COMMAND ${CMAKE_COMMAND} -E copy_if_different "${WINPTHREAD_DLL}" "${EXE_DIR}/libwinpthread-1.dll"
            DEPENDS "${WINPTHREAD_DLL}")
        add_custom_target(JacobiRoots_runtime DEPENDS "${EXE_DIR}/libwinpthread-1.dll")
        add_dependencies(JacobiRoots JacobiRoots_runtime)
    else()
        message(WARNING "libwinpthread-1.dll not found next to ${CMAKE_CXX_COMPILER}; "
                        "JacobiRoots.exe may need the compiler's bin directory on PATH to run.")
    endif()
endif()
