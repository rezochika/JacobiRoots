// Manual verifier fixture: pause the actual spawn immediately after successful CreateProcessW.
// Build separately; this is not linked into JacobiRoots or the default test suite.
#define _WIN32_WINNT 0x0A00
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <cstdio>
#include <cstdlib>
#include <cwchar>

static BOOL WINAPI paused_create(LPCWSTR application, LPWSTR command, LPSECURITY_ATTRIBUTES process_attributes,
        LPSECURITY_ATTRIBUTES thread_attributes, BOOL inherit, DWORD flags, LPVOID environment, LPCWSTR directory,
        LPSTARTUPINFOW startup, LPPROCESS_INFORMATION process) {
    BOOL ok = CreateProcessW(application, command, process_attributes, thread_attributes, inherit, flags,
                             environment, directory, startup, process);
    if (!ok) return FALSE;
    const wchar_t* event = _wgetenv(L"JR_STARTUP_PROBE_EVENT");
    const wchar_t* pid_file = _wgetenv(L"JR_STARTUP_PROBE_PID_FILE");
    if (!event || !pid_file) return TRUE;
    HANDLE ready = OpenEventW(EVENT_MODIFY_STATE, FALSE, event);
    FILE* output = _wfopen(pid_file, L"w");
    if (!ready || !output) {
        if (output) fclose(output);
        if (ready) CloseHandle(ready);
        TerminateProcess(process->hProcess, 97); WaitForSingleObject(process->hProcess, INFINITE);
        CloseHandle(process->hThread); CloseHandle(process->hProcess);
        return FALSE;
    }
    fprintf(output, "%lu %lu\n", process->dwProcessId, flags); fclose(output);
    SetEvent(ready); CloseHandle(ready);
    // The observer kills this exact parent while spawn() has not regained control.
    Sleep(INFINITE);
    return TRUE;
}
#define CreateProcessW paused_create
#define main jacobi_main
#define wmain jacobi_wmain
#include "../main.cpp"
#undef main
#undef wmain
int wmain(int argc, wchar_t** argv) { return jacobi_wmain(argc, argv); }
