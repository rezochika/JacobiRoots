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
# Select a different MPFR, e.g. a thread-safe build for -j (docs/verification.md).
set(JACOBI_MPFR_ROOT "" CACHE PATH "MPFR install prefix (include/mpfr.h, lib/libmpfr.a)")
# find_* otherwise keeps stale cached paths, even after a prefix change. Clear only MPFR;
# on returning to an unset root, resume the original toolchain/default search.
if(JACOBI_MPFR_ROOT OR _JACOBI_MPFR_PREVIOUS_ROOT)
    unset(MPFR_INCLUDE_DIR CACHE)
    unset(MPFR_INCLUDE_DIR)
    unset(MPFR_LIBRARY CACHE)
    unset(MPFR_LIBRARY)
endif()
set(_JACOBI_MPFR_PREVIOUS_ROOT "${JACOBI_MPFR_ROOT}" CACHE INTERNAL "Last selected MPFR prefix" FORCE)
if(JACOBI_MPFR_ROOT)
    find_path(MPFR_INCLUDE_DIR mpfr.h PATHS "${JACOBI_MPFR_ROOT}/include" NO_DEFAULT_PATH)
    find_library(MPFR_LIBRARY mpfr PATHS "${JACOBI_MPFR_ROOT}/lib" NO_DEFAULT_PATH)
    if(NOT MPFR_INCLUDE_DIR OR NOT MPFR_LIBRARY)
        message(FATAL_ERROR "JACOBI_MPFR_ROOT=${JACOBI_MPFR_ROOT}: no include/mpfr.h or lib/libmpfr.a there")
    endif()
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

find_package(Threads REQUIRED)   # -j: std::thread workers (a no-op on MinGW and glibc >= 2.34; -pthread on older glibc)

add_executable(JacobiRoots main.cpp)
target_include_directories(JacobiRoots PRIVATE ${MPFR_INCLUDE_DIR} ${GMP_INCLUDE_DIR})
target_link_libraries(JacobiRoots PRIVATE ${MPFR_LIBRARY} ${GMP_LIBRARY} Threads::Threads)   # mpfr before gmp

# Run the Python regression suite against this build, including multi-config output layouts.
include(CTest)
if(BUILD_TESTING)
    # Private behavior fixtures: the parallel probe includes the real source with entrypoints renamed; the hardware
    # probe is independent and asks the same C++ runtime. Neither changes the production CLI or its diagnostics.
    add_executable(jacobi_parallel_probe tests/parallel_probe.cpp)
    target_include_directories(jacobi_parallel_probe PRIVATE ${MPFR_INCLUDE_DIR} ${GMP_INCLUDE_DIR})
    target_link_libraries(jacobi_parallel_probe PRIVATE ${MPFR_LIBRARY} ${GMP_LIBRARY} Threads::Threads)
    add_executable(jacobi_hardware_probe tests/hardware_concurrency.cpp)
    target_link_libraries(jacobi_hardware_probe PRIVATE Threads::Threads)
    find_package(Python3 3.9 COMPONENTS Interpreter QUIET)
    if(Python3_Interpreter_FOUND)
        add_test(NAME jacobi_regression
            COMMAND "${Python3_EXECUTABLE}" -m unittest discover -s tests -t . -v)
        set_tests_properties(jacobi_regression PROPERTIES
            WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
            ENVIRONMENT "JACOBI_EXE=$<TARGET_FILE:JacobiRoots>;JACOBI_PARALLEL_PROBE=$<TARGET_FILE:jacobi_parallel_probe>;JACOBI_HARDWARE_PROBE=$<TARGET_FILE:jacobi_hardware_probe>"
            TIMEOUT 1200)
    else()
        message(STATUS "Python 3.9+ not found: regression tests are unavailable (set Python3_EXECUTABLE to enable them)")
    endif()
endif()

# MinGW: wmain with UTF-16 arguments (-municode); bake the GCC runtimes into the exe and keep the one remaining
# runtime DLL next to it, so the program also runs outside CLion (plain terminal, Explorer).  The DLL is restored
# by every build of the target in the default and CMAKE_RUNTIME_OUTPUT_DIRECTORY[_<CONFIG>] layouts (single- and
# multi-config generators); with a per-target output directory it is copied when the exe is linked.
if(MINGW)
    target_compile_options(JacobiRoots PRIVATE -municode)
    target_link_options(JacobiRoots PRIVATE -municode -static-libgcc -static-libstdc++)
    if(BUILD_TESTING)
        foreach(probe jacobi_parallel_probe jacobi_hardware_probe)
            target_link_options(${probe} PRIVATE -static-libgcc -static-libstdc++)
        endforeach()
    endif()
    set(WINPTHREAD_DLL "${COMPILER_BIN_DIR}/libwinpthread-1.dll")
    if(EXISTS "${WINPTHREAD_DLL}")
        # the exe's directory as CMake chooses it (a generator expression for multi-config generators)
        function(output_dir var out)                     # value of var if set: genex-first as is, else absolute
            set(dir "")
            if(DEFINED ${var})
                if(${var} MATCHES [[^\$<]])
                    set(dir "${${var}}")
                elseif(NOT "${${var}}" STREQUAL "")
                    get_filename_component(dir "${${var}}" ABSOLUTE BASE_DIR "${CMAKE_CURRENT_BINARY_DIR}")
                endif()
            endif()
            set(${out} "${dir}" PARENT_SCOPE)
        endfunction()
        get_property(MULTI_CONFIG GLOBAL PROPERTY GENERATOR_IS_MULTI_CONFIG)
        output_dir(CMAKE_RUNTIME_OUTPUT_DIRECTORY EXE_DIR)
        if(EXE_DIR STREQUAL "")
            set(EXE_DIR "${CMAKE_CURRENT_BINARY_DIR}")
        endif()
        if(MULTI_CONFIG)
            if(NOT EXE_DIR MATCHES [[\$<]])              # CMake appends the configuration unless it is a genex
                string(APPEND EXE_DIR "/$<CONFIG>")
            endif()
            foreach(cfg IN LISTS CMAKE_CONFIGURATION_TYPES)   # per-configuration directories take precedence
                string(TOUPPER "${cfg}" CFG)
                output_dir(CMAKE_RUNTIME_OUTPUT_DIRECTORY_${CFG} CFG_DIR)
                if(NOT CFG_DIR STREQUAL "")
                    set(EXE_DIR "$<IF:$<CONFIG:${cfg}>,${CFG_DIR},${EXE_DIR}>")
                endif()
            endforeach()
        else()
            string(TOUPPER "${CMAKE_BUILD_TYPE}" BUILD_TYPE)
            output_dir(CMAKE_RUNTIME_OUTPUT_DIRECTORY_${BUILD_TYPE} CFG_DIR)
            if(NOT CFG_DIR STREQUAL "")
                set(EXE_DIR "${CFG_DIR}")
            endif()
        endif()
        add_custom_command(OUTPUT "${EXE_DIR}/libwinpthread-1.dll"
            COMMAND ${CMAKE_COMMAND} -E make_directory "${EXE_DIR}"
            COMMAND ${CMAKE_COMMAND} -E copy_if_different "${WINPTHREAD_DLL}" "${EXE_DIR}/libwinpthread-1.dll"
            COMMAND ${CMAKE_COMMAND} -E touch_nocreate "${EXE_DIR}/libwinpthread-1.dll"
            DEPENDS "${WINPTHREAD_DLL}")
        target_sources(JacobiRoots PRIVATE "${EXE_DIR}/libwinpthread-1.dll")   # generated with the target
        add_custom_command(TARGET JacobiRoots POST_BUILD                        # other output layouts: next to the exe
            COMMAND ${CMAKE_COMMAND} -E copy_if_different "${WINPTHREAD_DLL}" "$<TARGET_FILE_DIR:JacobiRoots>")
        if(BUILD_TESTING)
            foreach(probe jacobi_parallel_probe jacobi_hardware_probe)
                target_sources(${probe} PRIVATE "${EXE_DIR}/libwinpthread-1.dll")
                add_custom_command(TARGET ${probe} POST_BUILD
                    COMMAND ${CMAKE_COMMAND} -E copy_if_different "${WINPTHREAD_DLL}" "$<TARGET_FILE_DIR:${probe}>")
            endforeach()
        endif()
    else()
        message(WARNING "libwinpthread-1.dll not found next to ${CMAKE_CXX_COMPILER}; "
                        "JacobiRoots.exe may need the compiler's bin directory on PATH to run.")
    endif()
endif()
