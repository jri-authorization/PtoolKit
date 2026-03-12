"""
Module for communication with PATHMON server of NonStop Server.

This module provides functions to communicate with the PATHMON server of NonStop Server using the PATHSEND protocol.
It uses the jriext.so library implemented in C to implement the functions of PATHSEND.

Examples:
    >>> from PtoolKit import TsmpServer
    >>> server = TsmpServer("$PM", "SERVER1")
    >>> server.setTimeout(500)
    >>> send_message = b"Hello, Server!"
    >>> response = server.service(send_message)
    >>> print(response.decode('utf-8'))

Note:
    To use this module, the jriext.so library is required.
"""

import ctypes
import os
from typing import Optional, Tuple

from PtoolKit.encoding_config import get_encoding


class PathsendErrorInfo(ctypes.Structure):
    """Structure to store PATHSEND error information"""

    _fields_ = [
        ("pathsend_error", ctypes.c_short),
        ("file_system_error", ctypes.c_short),
    ]


class TsmpServer:
    """
    Class for communicating with PATHMON server using PATHSEND protocol.

    This class manages communication with the PATHMON server of NonStop Server.
    Provides functions such as sending messages, receiving responses, and setting timeouts.

    Attributes:
        pathmon_name (str): PATHMON name
        server_name (str): Server name
        timeout (int): Timeout in milliseconds. -1 = 無限待機（setTimeout 未呼び出し時のデフォルト）
        ptoolkit: Instance of jriext.so library

    Note:
        All messages are sent and received as byte strings.
    """

    def __init__(self, pathmon_name: str, server_name: str):
        """
        Constructor for TsmpServer class.

        Args:
            pathmon_name (str): PATHMON name
            server_name (str): Server name

        Raises:
            TypeError: If pathmon_name or server_name is not a string
        """
        if not isinstance(pathmon_name, str):
            raise TypeError("pathmon_name must be a string")
        if not isinstance(server_name, str):
            raise TypeError("server_name must be a string")

        self.pathmon_name = pathmon_name
        self.server_name = server_name
        self.timeout = -1  # -1 = 無限待機（setTimeout 未呼び出し時のデフォルト）

        # Load jriext.so from dll directory
        dll_path = os.path.join(os.path.dirname(__file__), "dll", "jriext.so")
        self.ptoolkit = ctypes.CDLL(dll_path)

        # Set argument types for pathsend function
        self.ptoolkit.pathsend.argtypes = [
            ctypes.c_char_p,  # pathmon_name
            ctypes.c_short,  # pathmon_name_len
            ctypes.c_char_p,  # server_name
            ctypes.c_short,  # server_name_len
            ctypes.c_char_p,  # send_message
            ctypes.c_short,  # request_len
            ctypes.c_short,  # max_response_length
            ctypes.POINTER(ctypes.c_short),  # actual_response_length
            ctypes.c_short,  # timeout
        ]
        self.ptoolkit.pathsend.restype = ctypes.POINTER(ctypes.c_char)

        # Set argument types for pathsendInfo function
        self.ptoolkit.pathsendInfo.argtypes = []
        self.ptoolkit.pathsendInfo.restype = PathsendErrorInfo

    def setTimeout(self, timeout: int) -> None:
        """
        Set timeout value.

        Args:
            timeout (int): Timeout in milliseconds. -1 = 無限待機.

        Raises:
            TypeError: If timeout is not integer
            ValueError: If timeout is less than -1

        Example:
            >>> server = TsmpServer("$PM", "SERVER1")
            >>> server.setTimeout(500)  # 500ms
            >>> server.setTimeout(-1)   # 無限待機
        """
        if not isinstance(timeout, int):
            raise TypeError("timeout must be an integer")
        if timeout < -1:
            raise ValueError("timeout must be -1 (infinite) or non-negative")
        self.timeout = timeout

    def service(self, send_message: bytes, max_response_length: int = 1024) -> bytes:
        """
        Send message and receive response.

        This method sends the specified message to the PATHMON server and receives the response.
        Sending and receiving are performed synchronously.

        Args:
            send_message (bytes): Message to send
            max_response_length (int, optional): Maximum length of response buffer. Default is 1024 bytes.

        Returns:
            bytes: Response message received

        Raises:
            TypeError: If parameter type is incorrect
            RuntimeError: If error occurs during PATHSEND execution

        Example:
            >>> server = TsmpServer("$PM", "SERVER1")
            >>> msg = b"Hello, Server!"
            >>> response = server.service(msg)
            >>> print(response.decode('utf-8'))
        """
        if not isinstance(send_message, bytes):
            raise TypeError("send_message must be bytes")

        # Prepare parameters
        encoding = get_encoding()
        actual_length = ctypes.c_short(0)
        pathmon_name_bytes = self.pathmon_name.encode(encoding)
        server_name_bytes = self.server_name.encode(encoding)
        response_ptr = None

        # Call pathsend function
        response_ptr = self.ptoolkit.pathsend(
            pathmon_name_bytes,
            len(pathmon_name_bytes),
            server_name_bytes,
            len(server_name_bytes),
            send_message,
            len(send_message),
            max_response_length,
            ctypes.byref(actual_length),
            self.timeout,
        )

        if not response_ptr:
            # Always get error information on failure
            error_info = self.ptoolkit.pathsendInfo()
            print(
                "[ERROR] PATHSEND failed: pathsend_error={}, file_system_error={}".format(error_info.pathsend_error, error_info.file_system_error)
            )
            raise RuntimeError(
                "PATHSEND execution error: Failed to get response message"
            )

        # Always get error information
        error_info = self.ptoolkit.pathsendInfo()

        # Check error
        if error_info.pathsend_error != 0 or error_info.file_system_error != 0:
            raise RuntimeError(
                "PATHSEND execution error: Pathsend={}, FileSystem={}".format(
                    error_info.pathsend_error, error_info.file_system_error
                )
            )

        # Convert response message to Python bytes
        response = bytes(response_ptr[: actual_length.value])
        return response
