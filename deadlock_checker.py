import gdb

"""
The script should be run via GDB only.
It checks on the running program with paused threads, whether deadlock situation happened.
"""

LOCK_FUNC_NAME_TO_SCAN = "pthread_mutex_lock"
OWNER_TID_EXPR = "mutex.__data.__owner"
PLACEHOLDER_FOR_FRAME = "<?>"


class WaitingThread:
    def __init__(self, trace, wait_for_tid):
        self.trace = trace
        self.wait_for_tid = wait_for_tid
        self.deadlocked = None  # None means not set yet


def handle_frame(frame):
    name = frame.name()
    if not name:
        return None

    wait_for_tid = int(gdb.execute("print {}".format(OWNER_TID_EXPR), to_string=True).split()[2])\
        if LOCK_FUNC_NAME_TO_SCAN in name else None

    sal = frame.find_sal()
    trace = "{}::{}:{}".format(
        name,
        sal.symtab.filename if sal.symtab else PLACEHOLDER_FOR_FRAME,
        sal.line if sal.line != 0 else PLACEHOLDER_FOR_FRAME)

    return wait_for_tid, trace


def handle_selected_thread():
    trace = []
    wait_for_tid = None

    frame = gdb.selected_frame()
    while frame:
        frame.select()
        frame_info = handle_frame(frame)
        if frame_info:
            if not wait_for_tid:
                wait_for_tid = frame_info[0]
            trace.append(frame_info[1])
        frame = frame.older()

    return WaitingThread(trace, wait_for_tid) if wait_for_tid else None


def print_deadlock_info(waiting_threads):
    for (tid, waiting_thread) in waiting_threads.items():
        if waiting_thread.deadlocked:
            print("[Thread #{} is deadlocked with thread #{}]".format(tid, waiting_thread.wait_for_tid))
        else:
            print("[Thread #{} is waiting for thread #{}]".format(tid, waiting_thread.wait_for_tid))
        for frame in waiting_thread.trace:
            print("    {}".format(frame))
    print("[Deadlock info end]")


def check_for_deadlock_loop(tid, waiting_threads, visited_threads):
    if tid in visited_threads:  # Found a deadlock loop
        waiting_threads[tid].deadlocked = True
        return

    visited_threads.add(tid)

    if waiting_threads[tid].wait_for_tid not in waiting_threads:  # There is no loop
        waiting_threads[tid].deadlocked = False
        return

    check_for_deadlock_loop(waiting_threads[tid].wait_for_tid, waiting_threads, visited_threads)

    # Mark the remaining threads in the loop as deadlocked or not
    waiting_threads[tid].deadlocked = waiting_threads[waiting_threads[tid].wait_for_tid].deadlocked


def run_deadlock_checker():
    process = gdb.selected_inferior()

    waiting_threads = {}

    for thread in process.threads():
        thread.switch()
        waiting_thread = handle_selected_thread()

        if waiting_thread:
            waiting_threads[thread.ptid[1]] = waiting_thread

    deadlock_found = False

    for tid in waiting_threads:
        waiting_threads[tid].deadlocked is None and check_for_deadlock_loop(tid, waiting_threads, set())
        if waiting_threads[tid].deadlocked:
            deadlock_found = True

    if not deadlock_found:
        print("[Deadlock not found]")
        return

    print("[Deadlock found]")
    print_deadlock_info(waiting_threads)

    gdb.execute("quit")
    quit()


run_deadlock_checker()
