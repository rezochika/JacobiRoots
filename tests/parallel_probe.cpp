// Private fixture: execute the real source, without adding any production diagnostic or hook.
#if defined(_WIN32) && !defined(_WIN32_WINNT)
#define _WIN32_WINNT 0x0A00
#endif
#include <cstdarg>
#include <gmp.h>
#include <mpfr.h>
#include <condition_variable>
#include <set>
#include <stdexcept>
#include <thread>

static void probe_free_cache2(mpfr_free_cache_t);
#define main jacobi_original_main
#define wmain jacobi_original_wmain
#define mpfr_free_cache2 probe_free_cache2
#ifndef JACOBI_PROBE_SOURCE
#define JACOBI_PROBE_SOURCE "../main.cpp"
#endif
#include JACOBI_PROBE_SOURCE
#undef mpfr_free_cache2
#undef wmain
#undef main

static const std::thread::id probe_main_thread = std::this_thread::get_id();
static std::mutex probe_observer_guard;
static std::set<std::thread::id> probe_worker_ids;

static void probe_free_cache2(mpfr_free_cache_t flags) {
    mpfr_free_cache2(flags);                     // retain the real cleanup and all its effects
    if (on_worker_thread && std::this_thread::get_id() != probe_main_thread) {
        std::lock_guard<std::mutex> lock(probe_observer_guard);
        probe_worker_ids.insert(std::this_thread::get_id());
    }
}

static int probe_rendezvous() {
    if (!mpfr_buildopt_tls_p()) throw std::runtime_error("rendezvous requires thread-safe MPFR");
    std::mutex guard; std::condition_variable ready;
    std::set<std::thread::id> ids; size_t arrived = 0;
    const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(3);
    run_threads(3, 3, false, [&](size_t) {
        std::unique_lock<std::mutex> lock(guard);
        ids.insert(std::this_thread::get_id());
        ++arrived; ready.notify_all();
        if (!ready.wait_until(lock, deadline, [&]() { return arrived == 3; }))
            throw std::runtime_error("run_threads did not reach a concurrent 3-worker rendezvous");
    });
    if (ids.size() != 3 || ids.count(probe_main_thread))
        throw std::runtime_error("run_threads did not use 3 distinct non-main thread IDs");
    printf("concurrent_workers=3\n");
    return 0;
}

#ifdef __linux__
#include <poll.h>

struct ProbeEvent { pid_t worker; int stopped; };

static void probe_write(int fd, const void* data, size_t n) {
    const char* p = static_cast<const char*>(data);
    while (n) {
        ssize_t count = write(fd, p, n);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) _Exit(4);
        p += count; n -= static_cast<size_t>(count);
    }
}

static bool probe_read_event(int fd, ProbeEvent& event, std::chrono::steady_clock::time_point deadline) {
    char* p = reinterpret_cast<char*>(&event); size_t left = sizeof event;
    while (left && std::chrono::steady_clock::now() < deadline) {
        pollfd item{fd, POLLIN, 0};
        int rc = poll(&item, 1, 50);
        if (rc < 0 && errno == EINTR) continue;
        if (rc < 0) return false;
        if (rc == 0) continue;
        ssize_t count = read(fd, p, left);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) return false;
        p += count; left -= static_cast<size_t>(count);
    }
    return left == 0;
}

static bool probe_wait(pid_t pid, int& status, std::chrono::steady_clock::time_point deadline) {
    while (std::chrono::steady_clock::now() < deadline) {
        pid_t result = waitpid(pid, &status, WNOHANG);
        if (result == pid) return true;
        if (result < 0 && errno != EINTR) return false;
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    }
    return false;
}

static int probe_pdeathsig(const char* executable) {
    int previous = 0;
    if (prctl(PR_GET_CHILD_SUBREAPER, &previous) != 0 || prctl(PR_SET_CHILD_SUBREAPER, 1) != 0)
        throw std::runtime_error("cannot enable isolated child subreaper");
    int input[2]{-1, -1}, output[2]{-1, -1}, events[2]{-1, -1};
    pid_t parent = -1, worker = -1; bool parent_reaped = false, worker_reaped = false;
    auto cleanup = [&]() {
        if (parent > 0 && (!parent_reaped || !worker_reaped))
            kill(-parent, SIGKILL);                // covers a worker forked before its PID was reported
        if (parent > 0 && !parent_reaped) {
            kill(parent, SIGKILL); int status = 0;
            while (waitpid(parent, &status, 0) < 0 && errno == EINTR) {}
        }
        if (worker > 0 && !worker_reaped) {
            kill(worker, SIGKILL); int status = 0;
            while (waitpid(worker, &status, 0) < 0 && errno == EINTR) {}
        }
        // A worker whose initial PID event failed is adopted after the spawning parent is reaped.
        int status = 0;
        while (waitpid(-1, &status, 0) > 0 || errno == EINTR) {}
        for (int* pipe : {input, output, events}) for (int fd : {pipe[0], pipe[1]}) if (fd >= 0) close(fd);
        prctl(PR_SET_CHILD_SUBREAPER, previous);
    };
    try {
        if (pipe(input) != 0 || pipe(output) != 0 || pipe(events) != 0)
            throw std::runtime_error("cannot create fixture pipes");
        parent = fork();
        if (parent < 0) throw std::runtime_error("cannot fork spawning parent");
        if (parent == 0) {
            if (setpgid(0, 0) != 0) _Exit(4);
            close(events[0]);
            pid_t child = fork();
            if (child < 0) _Exit(4);
            if (child == 0) {
                if (dup2(input[0], STDIN_FILENO) < 0 || dup2(output[1], STDOUT_FILENO) < 0) _Exit(4);
                for (int* pipe : {input, output, events}) for (int fd : {pipe[0], pipe[1]}) close(fd);
                std::string expected = std::to_string(static_cast<long>(getppid()));
                execl(executable, executable, "--worker", expected.c_str(), static_cast<char*>(nullptr));
                _Exit(4);
            }
            ProbeEvent event{child, 0}; probe_write(events[1], &event, sizeof event);
            close(input[0]); close(output[1]);
            static const char request[] = "JACOBI 1 4 0/1 0/1 0 0\nR 1 64 0\n0 0 -\n.\n";
            probe_write(input[1], request, sizeof request - 1);
            FILE* response = fdopen(output[0], "r");
            if (!response) _Exit(4);
            std::string line;
            if (!read_line(response, line) || line.rfind("0 ", 0) != 0 || !read_line(response, line) || line != ".") _Exit(4);
            if (kill(child, SIGSTOP) != 0) _Exit(4);
            int status = 0; pid_t stopped;
            do { stopped = waitpid(child, &status, WUNTRACED); } while (stopped < 0 && errno == EINTR);
            if (stopped != child || !WIFSTOPPED(status) || WSTOPSIG(status) != SIGSTOP) _Exit(4);
            event.stopped = 1; probe_write(events[1], &event, sizeof event);
            for (;;) pause();
        }
        // The supervisor retains the input writer, so parent death cannot wake the stopped worker through EOF.
        close(input[0]); input[0] = -1; close(output[1]); output[1] = -1; close(events[1]); events[1] = -1;
        ProbeEvent event{};
        auto ready_deadline = std::chrono::steady_clock::now() + std::chrono::seconds(5);
        if (!probe_read_event(events[0], event, ready_deadline) || event.worker <= 0 || event.stopped != 0)
            throw std::runtime_error("worker PID was not reported");
        worker = event.worker;
        if (!probe_read_event(events[0], event, ready_deadline) || event.worker != worker || event.stopped != 1)
            throw std::runtime_error("real worker did not become ready and observably SIGSTOPped");
        if (kill(parent, SIGKILL) != 0) throw std::runtime_error("cannot kill spawning parent");
        int status = 0;
        auto death_deadline = std::chrono::steady_clock::now() + std::chrono::seconds(3);
        if (!probe_wait(parent, status, death_deadline)) throw std::runtime_error("spawning parent was not reaped");
        parent_reaped = true;
        if (!probe_wait(worker, status, death_deadline)) throw std::runtime_error("stopped worker survived parent death");
        worker_reaped = true;
        if (!WIFSIGNALED(status) || WTERMSIG(status) != SIGKILL)
            throw std::runtime_error("worker did not die from SIGKILL");
        pollfd item{output[0], POLLIN, 0};
        if (poll(&item, 1, 1000) <= 0) throw std::runtime_error("worker output did not reach EOF");
        char byte = 0;
        if (read(output[0], &byte, 1) != 0) throw std::runtime_error("worker output retained data or a writer");
        cleanup();
        printf("worker_ready=1 stopped=1 signal=9 eof=1 reaped=2\n");
        return 0;
    } catch (...) { cleanup(); throw; }
}
#endif

int main(int argc, char** argv) {
    try {
        if (argc == 2 && !strcmp(argv[1], "--rendezvous")) return probe_rendezvous();
        if (argc >= 2 && !strcmp(argv[1], "--cli")) {
            int result = start(argc - 1, argv + 1);
            fprintf(stderr, "observed_worker_threads=%lu\n", static_cast<unsigned long>(probe_worker_ids.size()));
            return result;
        }
#ifdef __linux__
        if (argc == 3 && !strcmp(argv[1], "--pdeathsig")) return probe_pdeathsig(argv[2]);
#endif
        // The actual CLI's process backend can still exec this fixture as --worker.
        return start(argc, argv);
    } catch (const std::exception& error) {
        fprintf(stderr, "parallel fixture: %s\n", error.what());
        return 1;
    }
}
