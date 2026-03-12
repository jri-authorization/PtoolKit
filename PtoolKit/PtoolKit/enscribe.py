import ctypes
import os
from typing import Optional, Union

from PtoolKit.encoding_config import get_encoding


class Enscribe:
    """Class for Enscribe file operations"""

    def __init__(self, filename: str):
        """
        Constructor

        Args:
            filename (str): Enscribe file name
        """
        self.filename = filename
        self.is_open = False
        self.filenum = -1

        # Load jriext.so
        dll_path = os.path.join(os.path.dirname(__file__), "dll", "jriext.so")
        self.ptoolkit = ctypes.CDLL(dll_path)

        # Set function prototypes
        self.ptoolkit.enscribe_open.argtypes = [
            ctypes.c_char_p,  # filename
            ctypes.c_short,  # filename_len
            ctypes.POINTER(ctypes.c_short),  # filenum
        ]
        self.ptoolkit.enscribe_open.restype = None

        self.ptoolkit.enscribe_setkey.argtypes = [
            ctypes.c_short,  # filenum
            ctypes.c_char_p,  # key
            ctypes.c_short,  # key_length
        ]
        self.ptoolkit.enscribe_setkey.restype = None

        self.ptoolkit.enscribe_read.argtypes = [
            ctypes.c_short,  # filenum
            ctypes.POINTER(ctypes.c_short)  # max_length
        ]
        self.ptoolkit.enscribe_read.restype = ctypes.POINTER(ctypes.c_char)

        self.ptoolkit.enscribe_readlock.argtypes = [
            ctypes.c_short,  # filenum
            ctypes.POINTER(ctypes.c_short)  # max_length
        ]
        self.ptoolkit.enscribe_readlock.restype = ctypes.POINTER(ctypes.c_char)

        self.ptoolkit.enscribe_write.argtypes = [
            ctypes.c_short,  # filenum
            ctypes.c_char_p,  # data
            ctypes.c_short,  # data_length
        ]
        self.ptoolkit.enscribe_write.restype = None

        self.ptoolkit.enscribe_writeupdateunlock.argtypes = [
            ctypes.c_short,  # filenum
            ctypes.c_char_p,  # data
            ctypes.c_short,  # data_length
        ]
        self.ptoolkit.enscribe_writeupdateunlock.restype = None

        self.ptoolkit.enscribe_getinfo.argtypes = [ctypes.c_short]  # filenum
        self.ptoolkit.enscribe_getinfo.restype = ctypes.c_short

        self.ptoolkit.enscribe_close.argtypes = [ctypes.c_short]  # filenum
        self.ptoolkit.enscribe_close.restype = None

        self.ptoolkit.enscribe_free_buffer.argtypes = [ctypes.POINTER(ctypes.c_char)]
        self.ptoolkit.enscribe_free_buffer.restype = None

    def open(self) -> None:
        """Open Enscribe file"""
        if self.is_open:
            raise RuntimeError("File is already open")

        encoding = get_encoding()
        filename_bytes = self.filename.encode(encoding)
        filenum_ref = ctypes.c_short(-1)
        self.ptoolkit.enscribe_open(filename_bytes, len(filename_bytes), ctypes.byref(filenum_ref))
        self.filenum = filenum_ref.value
        
        # Check if file was successfully opened
        if self.filenum == -1:
            raise RuntimeError(f"Failed to open Enscribe file: {self.filename}")
        
        self.is_open = True

    def key_position(self, key: Union[str, bytes]) -> None:
        """
        Set key position

        Args:
            key (Union[str, bytes]): Key to set position
        """
        if not self.is_open:
            raise RuntimeError("File is not open")

        encoding = get_encoding()
        if isinstance(key, str):
            key = key.encode(encoding)

        self.ptoolkit.enscribe_setkey(self.filenum, key, len(key))

    def read(self, max_length: int) -> Optional[bytes]:
        """
        Read record

        Args:
            max_length (int): Maximum message length

        Returns:
            Optional[bytes]: Data read. None if error.
        """
        if not self.is_open:
            raise RuntimeError("File is not open")

        # Create a ctypes short variable to pass by reference
        max_length_ref = ctypes.c_short(max_length)

        result_ptr = self.ptoolkit.enscribe_read(self.filenum, ctypes.byref(max_length_ref))
        if not result_ptr:
            return None

        try:
            # Copy data with actual record length
            actual_length = max_length_ref.value
            data = ctypes.string_at(result_ptr, actual_length)
        finally:
            # Free memory
            self.ptoolkit.enscribe_free_buffer(result_ptr)

        return data

    def read_update_lock(self, max_length: int) -> Optional[bytes]:
        """
        Read record with lock

        Args:
            max_length (int): Maximum message length

        Returns:
            Optional[bytes]: Data read. None if error.
        """
        if not self.is_open:
            raise RuntimeError("File is not open")

        # Create a ctypes short variable to pass by reference
        max_length_ref = ctypes.c_short(max_length)

        result_ptr = self.ptoolkit.enscribe_readlock(self.filenum, ctypes.byref(max_length_ref))
        if not result_ptr:
            return None

        try:
            # Copy data with actual record length
            actual_length = max_length_ref.value
            data = ctypes.string_at(result_ptr, actual_length)
        finally:
            # Free memory
            self.ptoolkit.enscribe_free_buffer(result_ptr)

        return data

    def write(self, data: Union[str, bytes]) -> None:
        """
        Write record

        Args:
            data (Union[str, bytes]): Data to write
        """
        if not self.is_open:
            raise RuntimeError("File is not open")

        encoding = get_encoding()
        if isinstance(data, str):
            data = data.encode(encoding)

        self.ptoolkit.enscribe_write(self.filenum, data, len(data))

    def write_update_unlock(self, data: Union[str, bytes]) -> None:
        """
        Update record and unlock

        Args:
            data (Union[str, bytes]): Data to write
        """
        if not self.is_open:
            raise RuntimeError("File is not open")

        encoding = get_encoding()
        if isinstance(data, str):
            data = data.encode(encoding)

        self.ptoolkit.enscribe_writeupdateunlock(self.filenum, data, len(data))

    def delete(self) -> None:
        """
        Delete record by writing NULL data with WRITEUPDATELOCKX

        This method deletes a record by writing NULL (empty) data using
        WRITEUPDATELOCKX operation. The record must be locked before calling this method.
        """
        if not self.is_open:
            raise RuntimeError("File is not open")

        # Create NULL data (empty bytes)
        null_data = b""

        # Use WRITEUPDATELOCKX with NULL data to delete the record
        self.ptoolkit.enscribe_writeupdateunlock(self.filenum, null_data, 0)

    def get_last_call_status(self) -> int:
        """
        Get last IO operation error code

        Returns:
            int: Error code
        """
        if not self.is_open:
            raise RuntimeError("File is not open")

        return self.ptoolkit.enscribe_getinfo(self.filenum)

    def close(self) -> None:
        """Close Enscribe file"""
        if not self.is_open:
            return

        self.ptoolkit.enscribe_close(self.filenum)
        self.is_open = False
        self.filenum = -1

    def __enter__(self):
        """Context manager entry point"""
        self.open()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit point"""
        self.close()
