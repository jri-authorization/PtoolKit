import ctypes
import os
import sys
from ctypes import *

from PtoolKit.encoding_config import get_encoding


class Process:
    """Class for NonStop Server inter-process communication"""

    def __init__(self, process_name):
        """
        Constructor for Process class

        Args:
            process_name (str): Target process name for communication
        """
        self.process_name = process_name
        self.filenum = -1

        # Load jriext.so
        try:
            self.dll = ctypes.CDLL(
                os.path.join(os.path.dirname(__file__), "dll", "jriext.so")
            )
        except Exception as e:
            raise RuntimeError("Failed to load jriext.so: {}".format(e))

        # Set argument and return types for functions
        self.dll.process_open.argtypes = [c_char_p, POINTER(c_short)]
        self.dll.process_open.restype = None

        self.dll.process_write.argtypes = [c_short, c_char_p, c_short]
        self.dll.process_write.restype = None

        self.dll.process_writeread.argtypes = [c_short, c_char_p, c_short, c_short, POINTER(ctypes.c_ushort)]
        self.dll.process_writeread.restype = c_void_p

        self.dll.process_free_buffer.argtypes = [c_void_p]
        self.dll.process_free_buffer.restype = None

        self.dll.process_close.argtypes = [c_short]
        self.dll.process_close.restype = None

    def open(self):
        """
        Open process

        Raises:
            RuntimeError: If failed to open process
        """
        # Use SJIS encoding for NonStop server (can be overridden by PTOOLKIT_ENCODING env var)
        encoding = get_encoding()
        process_name_bytes = self.process_name.encode(encoding)
        filenum_ref = c_short(-1)
        self.dll.process_open(process_name_bytes, byref(filenum_ref))
        self.filenum = filenum_ref.value

    def write(self, message):
        """
        Send message using WRITEX

        Args:
            message (bytes or str): Message to send. If str, will be encoded using configured encoding (default: shift_jis).

        Raises:
            RuntimeError: If failed to send message
            TypeError: If argument type is invalid
        """
        encoding = get_encoding()
        if isinstance(message, str):
            message = message.encode(encoding)
        elif not isinstance(message, bytes):
            raise TypeError("Message must be bytes or str")

        self.dll.process_write(self.filenum, message, len(message))

    def service(self, message, max_response_length=1024):
        """
        Send message and receive response

        Args:
            message (bytes or str): Message to send. If str, will be encoded using configured encoding (default: shift_jis).
            max_response_length (int, optional): Maximum response length. Default is 1024.

        Returns:
            bytes: Response message received (SJIS encoded for NonStop server)

        Raises:
            RuntimeError: If failed to send/receive message
            TypeError: If argument type is invalid
        """
        encoding = get_encoding()
        if isinstance(message, str):
            message = message.encode(encoding)
        elif not isinstance(message, bytes):
            raise TypeError("Message must be bytes or str")

        # Prepare actual_response_length parameter (unsigned short as per WRITEREADX specification)
        actual_length = ctypes.c_ushort(0)

        response_ptr = self.dll.process_writeread(
            self.filenum, message, len(message), max_response_length, ctypes.byref(actual_length)
        )
        if not response_ptr:
            raise RuntimeError("Failed to send/receive message")
        try:
            # Return only the actual response length
            response_data = bytes(ctypes.string_at(response_ptr, actual_length.value))
            return response_data
        finally:
            self.dll.process_free_buffer(response_ptr)

    def close(self):
        """Close process"""
        if self.filenum >= 0:
            self.dll.process_close(self.filenum)
            self.filenum = -1
