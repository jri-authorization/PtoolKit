"""
Module for operating RECEIVE file of NonStop Server.

This module provides functions to operate the $RECEIVE file of NonStop Server.
It uses the jriext.so library implemented in C to implement the functions of $RECEIVE.

Examples:
    >>> from PtoolKit import RECEIVE
    >>> receiver = RECEIVE()
    >>> receiver.open()  # Open $RECEIVE
    >>> message = receiver.read()
    >>> print(message.decode('utf-8'))
    >>> receiver.reply(b"Response message")
    >>> receiver.close()

Note:
    To use this module, the jriext.so library is required.
"""

import ctypes
import os
from ctypes import *
from typing import Optional, Tuple

from PtoolKit.encoding_config import get_encoding


class RECEIVE:
    """
    Class for operating $RECEIVE file.

    This class manages communication with the $RECEIVE file of NonStop Server.
    Provides functions such as receiving messages and sending replies.

    Note:
        All messages are sent and received as byte strings.
    """

    def __init__(self):
        """
        Constructor for RECEIVE class.
        The $RECEIVE file is not opened automatically.
        You must explicitly call the open() method to open it.
        """
        # Load jriext.so
        dll_path = os.path.join(os.path.dirname(__file__), "dll", "jriext.so")
        self.ptoolkit = ctypes.CDLL(dll_path)

        # Set function prototypes
        self.ptoolkit.open_receive.argtypes = []
        self.ptoolkit.open_receive.restype = ctypes.c_short

        self.ptoolkit.read_receive.argtypes = [
            ctypes.c_char_p,  # buffer
            ctypes.POINTER(ctypes.c_short),  # read_count
            ctypes.c_short,  # max_read
            ctypes.POINTER(ctypes.c_short),  # error
        ]
        self.ptoolkit.read_receive.restype = ctypes.POINTER(ctypes.c_char)

        self.ptoolkit.reply_receive.argtypes = [
            ctypes.c_char_p,  # buffer
            ctypes.c_short,  # write_count
        ]
        self.ptoolkit.reply_receive.restype = ctypes.c_short

        self.ptoolkit.close_receive.argtypes = []
        self.ptoolkit.close_receive.restype = ctypes.c_short

        # Variable to manage open count
        self._open_count = 0

    def open(self) -> None:
        """
        Open $RECEIVE file.

        Raises:
            RuntimeError: If failed to open $RECEIVE file
        """
        error = self.ptoolkit.open_receive()
        if error != 0:
            raise RuntimeError("Failed to open $RECEIVE: error {}".format(error))

    def read(self, max_length: int = 1024) -> Optional[bytes]:
        """
        Read message from $RECEIVE.

        Args:
            max_length (int): Maximum number of bytes to read. Default is 1024 bytes.

        Returns:
            Optional[bytes]: Data read. None if error.

        Raises:
            TypeError: If max_length is not integer
            ValueError: If max_length is less than or equal to 0
        """
        if not isinstance(max_length, int):
            raise TypeError("max_length must be an integer")
        if max_length <= 0:
            raise ValueError("max_length must be positive")

        while True:
            buffer = ctypes.create_string_buffer(max_length)
            read_count = ctypes.c_short()
            error = ctypes.c_short()

            result = self.ptoolkit.read_receive(
                buffer,
                ctypes.byref(read_count),
                ctypes.c_short(max_length),
                ctypes.byref(error),
            )

            if error.value != 0:
                return None

            if not result:
                return None

            # System message handling
            encoding = get_encoding()
            message_data = bytes(result[: read_count.value])
            message_str = message_data.decode(encoding, errors="ignore")

            if message_str == "OPEN" or message_str == "CLOSE":
                # If open or close message, reply with NULL (empty bytes)
                self.reply(b"")
                if message_str == "OPEN":
                    self._open_count += 1
                elif message_str == "CLOSE":
                    self._open_count -= 1
                    if self._open_count == 0:
                        return None  # If open count becomes 0
                continue  # Continue to read next message
            elif message_str == "OTHER":
                # If OTHER, retry read
                continue

            # Normal message
            return message_data

    def reply(self, data: bytes) -> None:
        """
        Send reply to $RECEIVE.

        Args:
            data (bytes): Data to send

        Raises:
            TypeError: If data is not bytes
            RuntimeError: If failed to send
        """
        encoding = get_encoding()
        if not isinstance(data, bytes):
            if isinstance(data, str):
                data = data.encode(encoding)
            else:
                raise TypeError("data must be bytes or str")

        error = self.ptoolkit.reply_receive(data, ctypes.c_short(len(data)))
        if error != 0:
            raise RuntimeError("Failed to reply to $RECEIVE: error {}".format(error))

    def close(self) -> None:
        """
        Close $RECEIVE.

        Raises:
            RuntimeError: If failed to close
        """
        error = self.ptoolkit.close_receive()
        if error != 0:
            raise RuntimeError("Failed to close $RECEIVE: error {}".format(error))
        self._open_count = 0

    @property
    def open_count(self) -> int:
        """Get current open count"""
        return self._open_count

    def __del__(self):
        """Destructor: Close $RECEIVE if needed"""
        try:
            self.close()
        except:
            pass  # Ignore errors in destructor
