import sys
import subprocess
import time
import os
import re

from subprocess import PIPE
from signal import SIGINT
from multiprocessing import Process

"""
The script tries to detect deadlock situation related to wrong using of mutexes,
via running the program and script with that program, or attach to the running program.

The script supports only programs which use `pthread_mutex_lock` function from GLIBC to lock a mutex.

GDB is used to analyse the running program so it's required to install it on your system and specify in $PATH.
"""

SCRIPT_DIR = os.path.dirname(os.path.realpath(__file__))
CHECKER_PATH = "{}/deadlock_checker.py".format(SCRIPT_DIR)
CHECK_INTERVAL = 5  # in seconds, deadlock checker will be run every n seconds

if len(sys.argv) < 3:
    sys.exit("ERROR: target program to monitor deadlocks is not set. "
             "Please either specify path to a binary file to run via `run-with <path_to_binary>` "
             "or process id via `attach-to <process id>`")

# Run the specified program with the script, or attach to the existing process
running_mode = sys.argv[1]

if running_mode == "run-with":
    bin_file_path = sys.argv[2]
    if not os.path.exists(bin_file_path):
        sys.exit("ERROR: binary file `{}` doesn't exist.".format(bin_file_path))

    print("NOTICE: `run-with` mode doesn't provide any interaction facilities for the running program "
          "in the command line, including output of the program wouldn't be shown. "
          "If you need that, please run the program normally and use `attach-to` mode.")

    gdb_run_options = ["-ex", "run", sys.argv[2]]
elif running_mode == "attach-to":
    pid = sys.argv[2]
    if not pid.isdigit():
        sys.exit("ERROR: wrong process id. It should be numerical.")
    gdb_run_options = ["-p", sys.argv[2]]
else:
    sys.exit("ERROR: wrong first parameter. "
             "Please either specify path to binary to run via `run-with <path_to_binary>` "
             "or process id via `attach-to <process id>`")

verbose_enabled = False

if len(sys.argv) == 4:
    if sys.argv[3] != "verbose":
        sys.exit("ERROR: wrong third parameter. If it's specified, "
                 "it should be equal to `verbose` to set verbose_enabled mode")
    verbose_enabled = True


def handle_gdb_output(line):
    new_thread_search_result = re.search("\[New Thread (.*?)\]$", line)
    if new_thread_search_result:
        if verbose_enabled:
            print("LOG: thread #{} was created".format(new_thread_search_result.group(1)))
            sys.stdout.flush()
        return True

    thread_exited_search_result = re.search("\[Thread (.*?) exited\]$", line)
    if thread_exited_search_result:
        if verbose_enabled:
            print("LOG: thread #{} exited".format(thread_exited_search_result.group(1)))
            sys.stdout.flush()
        return True

    program_terminated_search_result = re.search("^Program terminated with signal (.*?), Aborted.$", line)
    if program_terminated_search_result:
        if verbose_enabled:
            print("LOG: program terminated with {}".format(program_terminated_search_result.group(1)))
            sys.stdout.flush()
        quit(2)

    program_exited_search_result = re.search("\[Inferior (.*?) exited normally\]$", line)
    if program_exited_search_result:
        if verbose_enabled:
            print("LOG: the program exited with code 0")
            sys.stdout.flush()
        quit(0)

    return False


def handle_deadlock_checker_output(line, stdout, stdin):
    if line.endswith("[Deadlock not found]"):
        if verbose_enabled:
            print("LOG: deadlock not found, next attempt in 5 second...")
            sys.stdout.flush()
        stdin.flush()
        stdin.write(b"continue\n")
        return True

    if line.endswith("[Deadlock found]"):
        if verbose_enabled:
            print("LOG: deadlock detailed information below")
            sys.stdout.flush()
            while True:
                line = stdout.readline()
                if not line:
                    continue
                line = line.rstrip()
                if line.endswith("[Deadlock info end]"):
                    break
                print("    {}".format(line))
            print("LOG: deadlock found")
        quit(1)

    return False


def watch_on_output(stdout, stdin):
    while True:
        line = stdout.readline()
        if not line:
            continue
        line = line.rstrip()

        handle_gdb_output(line) or handle_deadlock_checker_output(line, stdout, stdin)


def run_deadlock_checker_with_interval(gdb_process, output_watcher_process):
    attempt_number = 1

    while True:
        time.sleep(CHECK_INTERVAL)

        if not output_watcher_process.is_alive():
            if output_watcher_process.exitcode == 1:  # exit code 1 means deadlock checker found a deadlock
                if verbose_enabled:
                    print("NOTICE: the target program keeps running")
                print("Failed")
            else:
                # other exit codes (0 -- the target program exited normally, and 2 -- the program terminated)
                # are considered as `Passed` result of the deadlock monitor
                print("Passed")
            gdb_process.terminate()
            quit()

        if verbose_enabled:
            print("LOG: deadlock check attempt #{}...".format(attempt_number))
            print("LOG: program is still running, send SIGINT to GDB to check deadlocks...")
            sys.stdout.flush()

        gdb_process.send_signal(SIGINT)

        gdb_process.stdin.flush()
        gdb_process.stdin.write("source {}\n".format(CHECKER_PATH).encode())

        attempt_number += 1


def run_monitor():
    # Run GDB with program or pid provided
    gdb_process = subprocess.Popen(["gdb", "-q", "-ex", "set confirm off"] + gdb_run_options,
                                   stdout=PIPE, stdin=PIPE, stderr=PIPE)

    # Watch on GDB and deadlock checker output
    output_watcher_process = Process(target=watch_on_output, args=(gdb_process.stdout, gdb_process.stdin))
    output_watcher_process.start()

    run_deadlock_checker_with_interval(gdb_process, output_watcher_process)


run_monitor()
