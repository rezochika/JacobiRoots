"""Manual event-synchronized verifier for the suspended-worker creation window.

Build windows_startup_probe.cpp against the application's GMP/MPFR, then pass --probe PATH.
No test hooks are compiled into the application; this command is outside default unittest discovery.
"""
import argparse
import ctypes
from ctypes import wintypes
import json
import os
import pathlib
import subprocess
import tempfile
import threading
import uuid


def verify(probe, untied=False):
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
    kernel.CreateEventW.restype = wintypes.HANDLE
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel.TerminateProcess.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    name = 'Local\\JacobiRootsStartup-' + str(uuid.uuid4())
    event = kernel.CreateEventW(None, True, False, name)
    if not event:
        raise ctypes.WinError(ctypes.get_last_error())
    child = None
    proc = None
    ended = threading.Event()
    stderr = []
    result = dict(untied=untied)
    try:
        with tempfile.TemporaryDirectory(prefix='jr-startup-') as folder:
            pid_file = pathlib.Path(folder) / 'child.txt'
            env = {key: value for key, value in os.environ.items() if not key.startswith('JACOBI_')}
            env.update(JACOBI_PARALLEL='process', JR_STARTUP_PROBE_EVENT=name, JR_STARTUP_PROBE_PID_FILE=str(pid_file))
            if untied:
                env['JACOBI_PARALLEL_NO_JOB'] = '1'
            proc = subprocess.Popen([str(pathlib.Path(probe).resolve()), '-n', '4', '-j', '2'],
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            if kernel.WaitForSingleObject(event, 15000) != 0:
                raise RuntimeError('actual successful CreateProcessW was not observed within 15 seconds')
            pid, flags = map(int, pid_file.read_text().split())
            child = kernel.OpenProcess(0x00100000 | 0x0001 | 0x1000, False, pid)
            if not child:
                raise ctypes.WinError(ctypes.get_last_error())
            if kernel.WaitForSingleObject(child, 0) != 258 or not flags & 0x00000004:
                raise RuntimeError('observer did not acquire a live CREATE_SUSPENDED child')
            def drain():
                stderr.append(proc.stderr.read())
                ended.set()
            reader = threading.Thread(target=drain, daemon=True)
            reader.start()
            proc.kill()
            parent_rc = proc.wait(timeout=10)
            child_terminated = kernel.WaitForSingleObject(child, 5000) == 0
            stderr_eof = ended.wait(1)
            result.update(parent_pid=proc.pid, child_pid=pid, flags=flags, parent_returncode=parent_rc,
                          child_terminated=child_terminated, stderr_eof=stderr_eof)
            expected = (not untied, not untied)
            result['passed'] = (child_terminated, stderr_eof) == expected
    finally:
        if proc is not None and proc.poll() is None:
            proc.kill()
            proc.wait(timeout=10)
        if child:
            if kernel.WaitForSingleObject(child, 0) == 258:
                if not kernel.TerminateProcess(child, 99):
                    raise ctypes.WinError(ctypes.get_last_error())
            result['child_cleaned'] = kernel.WaitForSingleObject(child, 10000) == 0
            kernel.CloseHandle(child)
            if not result['child_cleaned']:
                raise RuntimeError('exact observed child was not cleaned up')
        if proc is not None:
            if child and not ended.wait(10):
                raise RuntimeError('captured stderr still held after exact-child cleanup')
            if stderr and stderr[0] != b'':
                raise RuntimeError('unexpected worker diagnostic: ' + repr(stderr[0]))
            for stream in (proc.stdout, proc.stderr):
                stream.close()
        kernel.CloseHandle(event)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', required=True, help='separately compiled windows_startup_probe executable')
    parser.add_argument('--untied', action='store_true', help='prove the explicit NO_JOB test bypass leaves the child untied')
    args = parser.parse_args()
    if os.name != 'nt':
        parser.error('this focused verifier requires Windows')
    result = verify(args.probe, args.untied)
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
