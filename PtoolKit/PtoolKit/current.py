import ctypes
import os
import queue
import sys
import threading
from ctypes import *


class Current:
    """Class for NonStop Server transaction control (executes TMF operations in dedicated thread)"""

    def __init__(self):
        """Constructor for Current class"""
        # Load jriext.so
        try:
            self.dll = ctypes.CDLL(
                os.path.join(os.path.dirname(__file__), "dll", "jriext.so")
            )
        except Exception as e:
            raise RuntimeError("Failed to load jriext.so: {}".format(e))

        # Set argument types for functions
        self.dll.current_begin.argtypes = []
        self.dll.current_commit.argtypes = []
        self.dll.current_rollback.argtypes = []

        # For thread control
        self._cmd_queue = queue.Queue()
        self._result_queue = queue.Queue()
        self._worker = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker.start()

    def _worker_loop(self):
        while True:
            cmd, args = self._cmd_queue.get()
            if cmd == "begin":
                try:
                    self.dll.current_begin()
                    self._result_queue.put(None)
                except Exception as e:
                    self._result_queue.put(e)
            elif cmd == "commit":
                try:
                    self.dll.current_commit()
                    self._result_queue.put(None)
                except Exception as e:
                    self._result_queue.put(e)
            elif cmd == "rollback":
                try:
                    self.dll.current_rollback()
                    self._result_queue.put(None)
                except Exception as e:
                    self._result_queue.put(e)
            elif cmd == "exit":
                break

    def _call(self, cmd, *args):
        self._cmd_queue.put((cmd, args))
        result = self._result_queue.get()
        if isinstance(result, Exception):
            raise result
        return result

    def begin(self):
        """
        Begin transaction (executed in dedicated thread)
        """
        return self._call("begin")

    def commit(self):
        """
        Commit transaction (executed in dedicated thread)
        """
        return self._call("commit")

    def rollback(self):
        """
        Rollback transaction (executed in dedicated thread)
        """
        return self._call("rollback")

    def close(self):
        self._cmd_queue.put(("exit", ()))
