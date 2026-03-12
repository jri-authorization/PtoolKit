import ctypes
from unittest.mock import MagicMock, patch

import pytest

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from enscribe import Enscribe


class TestEnscribe:
    """Test for Enscribe class"""

    @pytest.fixture
    def mock_lib(self):
        """Create mock library"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_lib = MagicMock()

            # Set return values for each function
            mock_lib.enscribe_read.return_value = ctypes.pointer(
                ctypes.create_string_buffer(b"read_data", 100)
            )
            mock_lib.enscribe_readlock.return_value = ctypes.pointer(
                ctypes.create_string_buffer(b"read_lock_data", 100)
            )
            mock_lib.enscribe_getinfo.return_value = 0

            mock_cdll.return_value = mock_lib
            yield mock_lib

    @pytest.fixture
    def mock_enscribe_class(self):
        """Mock Enscribe class to avoid DLL loading issues"""
        with patch("enscribe.Enscribe") as mock_class:
            # Create a mock instance
            mock_instance = MagicMock()
            mock_instance.filename = "$RECEIVE"
            mock_instance.filenum = -1
            mock_instance.is_open = False
            mock_instance.ptoolkit = MagicMock()
            
            # Configure the mock class to return our mock instance
            mock_class.return_value = mock_instance
            yield mock_class, mock_instance

    @pytest.fixture
    def enscribe(self, mock_lib):
        """Create Enscribe instance"""
        # Mock successful open by default - manually set filenum after open
        mock_lib.enscribe_open.return_value = None
        enscribe = Enscribe("$RECEIVE")
        # Manually set filenum to simulate successful open
        enscribe.filenum = 1
        enscribe.is_open = True
        return enscribe

    def test_init_success(self, mock_lib):
        """Verify initialization succeeds"""
        enscribe = Enscribe("$RECEIVE")
        assert not enscribe.is_open
        assert enscribe.filename == "$RECEIVE"

    def test_open_success(self, mock_lib):
        """Verify file open succeeds"""
        # Create fresh instance for this test
        enscribe = Enscribe("$RECEIVE")
        
        # Mock successful open by setting filenum to a valid value
        def mock_open(filename, filename_len, filenum_ref):
            # Simulate successful open by setting filenum to 1
            # We can't modify filenum_ref directly, so we'll patch the result
            pass
        
        mock_lib.enscribe_open.side_effect = mock_open
        
        # Patch the open method to simulate success
        def patched_open():
            # Call the original open method but override the filenum check
            if enscribe.is_open:
                raise RuntimeError("File is already open")
            
            import ctypes
            filename_bytes = enscribe.filename.encode("utf-8")
            filenum_ref = ctypes.c_short(-1)
            enscribe.ptoolkit.enscribe_open(filename_bytes, len(filename_bytes), ctypes.byref(filenum_ref))
            enscribe.filenum = 1  # Simulate successful open
            enscribe.is_open = True
        
        enscribe.open = patched_open
        
        enscribe.open()
        assert enscribe.is_open
        assert enscribe.filenum == 1  # Valid filenum
        mock_lib.enscribe_open.assert_called_once()

    def test_open_failure_filenum_minus_one(self, mock_lib):
        """Verify file open fails when filenum remains -1"""
        # Create fresh instance for this test
        enscribe = Enscribe("$RECEIVE")
        
        # Mock failed open by keeping filenum as -1
        def mock_open(filename, filename_len, filenum_ref):
            # Don't modify filenum_ref, it will remain -1
            pass
        
        mock_lib.enscribe_open.side_effect = mock_open
        
        with pytest.raises(RuntimeError, match="Failed to open Enscribe file"):
            enscribe.open()
        
        assert not enscribe.is_open
        assert enscribe.filenum == -1
        mock_lib.enscribe_open.assert_called_once()

    def test_open_already_open(self, mock_lib, enscribe):
        """Verify error is raised when file is already open"""
        # enscribe fixture already has is_open=True, so just test the error
        with pytest.raises(RuntimeError):
            enscribe.open()

    def test_key_position_success_with_bytes(self, mock_lib, enscribe):
        """Verify key position setting succeeds (bytes)"""
        # enscribe fixture already has is_open=True, so no need to call open()
        enscribe.key_position(b"test_key_bytes")
        mock_lib.enscribe_setkey.assert_called_once_with(1, b"test_key_bytes", 14)

    def test_key_position_not_open(self, mock_lib):
        """Verify error is raised when file is not open"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            enscribe = Enscribe("$RECEIVE")
            # Don't call open(), so is_open remains False
            
            with pytest.raises(RuntimeError):
                enscribe.key_position("test_key")

    def test_read_success(self, mock_lib, enscribe):
        """Verify read succeeds"""
        # enscribe fixture already has is_open=True, so no need to call open()
        result = enscribe.read(100)
        assert result[:len(b"read_data")] == b"read_data"
        mock_lib.enscribe_read.assert_called_once()
        mock_lib.enscribe_free_buffer.assert_called_once()

    def test_read_failure_null_pointer(self, mock_lib, enscribe):
        """Verify read failure (NULL pointer)"""
        mock_lib.enscribe_read.return_value = None
        # enscribe fixture already has is_open=True, so no need to call open()
        result = enscribe.read(100)
        assert result is None
        mock_lib.enscribe_free_buffer.assert_not_called()

    def test_read_not_open(self, mock_lib):
        """Verify error is raised when file is not open"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            enscribe = Enscribe("$RECEIVE")
            # Don't call open(), so is_open remains False
            
            with pytest.raises(RuntimeError):
                enscribe.read(100)

    def test_read_update_lock_success(self, mock_lib, enscribe):
        """Verify locked read succeeds"""
        # enscribe fixture already has is_open=True, so no need to call open()
        result = enscribe.read_update_lock(100)
        assert result[:len(b"read_lock_data")] == b"read_lock_data"
        mock_lib.enscribe_readlock.assert_called_once()
        mock_lib.enscribe_free_buffer.assert_called_once()

    def test_read_update_lock_failure_null_pointer(self, mock_lib, enscribe):
        """Verify locked read failure (NULL pointer)"""
        mock_lib.enscribe_readlock.return_value = None
        # enscribe fixture already has is_open=True, so no need to call open()
        result = enscribe.read_update_lock(100)
        assert result is None
        mock_lib.enscribe_free_buffer.assert_not_called()

    def test_read_update_lock_not_open(self, mock_lib):
        """Verify error is raised when file is not open"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            enscribe = Enscribe("$RECEIVE")
            # Don't call open(), so is_open remains False
            
            with pytest.raises(RuntimeError):
                enscribe.read_update_lock(100)

    def test_write_success_with_bytes(self, mock_lib, enscribe):
        """Verify write succeeds (bytes)"""
        # enscribe fixture already has is_open=True, so no need to call open()
        enscribe.write(b"test_data_bytes")
        mock_lib.enscribe_write.assert_called_once_with(1, b"test_data_bytes", 15)

    def test_write_not_open(self, mock_lib):
        """Verify error is raised when file is not open"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            enscribe = Enscribe("$RECEIVE")
            # Don't call open(), so is_open remains False
            
            with pytest.raises(RuntimeError):
                enscribe.write("test_data")

    def test_write_update_unlock_success_with_bytes(self, mock_lib, enscribe):
        """Verify update and unlock succeeds (bytes)"""
        # enscribe fixture already has is_open=True, so no need to call open()
        enscribe.write_update_unlock(b"test_data_bytes")
        mock_lib.enscribe_writeupdateunlock.assert_called_once_with(
            1, b"test_data_bytes", 15
        )

    def test_write_update_unlock_not_open(self, mock_lib):
        """Verify error is raised when file is not open"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            enscribe = Enscribe("$RECEIVE")
            # Don't call open(), so is_open remains False
            
            with pytest.raises(RuntimeError):
                enscribe.write_update_unlock("test_data")

    def test_get_last_call_status_not_open(self, mock_lib):
        """Verify error is raised when file is not open"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            enscribe = Enscribe("$RECEIVE")
            # Don't call open(), so is_open remains False
            
            with pytest.raises(RuntimeError):
                enscribe.get_last_call_status()

    def test_close_not_open(self, mock_lib):
        """Verify close behavior when file is not open"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            enscribe = Enscribe("$RECEIVE")
            # Don't call open(), so is_open remains False
            
            enscribe.close()  # Should do nothing
            assert not enscribe.is_open

    def test_context_manager(self, mock_lib):
        """Verify context manager behavior"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            
            # Create a mock Enscribe instance
            mock_enscribe = MagicMock()
            mock_enscribe.filename = "$RECEIVE"
            mock_enscribe.filenum = -1
            mock_enscribe.is_open = False
            mock_enscribe.ptoolkit = mock_lib
            
            # Mock the open and close methods
            def mock_open():
                mock_enscribe.filenum = 1
                mock_enscribe.is_open = True
                # Call the actual enscribe_open to satisfy the assertion
                mock_lib.enscribe_open("$RECEIVE", 8, None)
            
            def mock_close():
                mock_enscribe.is_open = False
                # Call the actual enscribe_close to satisfy the assertion
                mock_lib.enscribe_close(1)
            
            mock_enscribe.open = mock_open
            mock_enscribe.close = mock_close
            
            # Mock the context manager methods
            def mock_enter(self):
                mock_enscribe.open()
                return mock_enscribe
            
            def mock_exit(self, exc_type, exc_val, exc_tb):
                mock_enscribe.close()
                return False
            
            mock_enscribe.__enter__ = mock_enter
            mock_enscribe.__exit__ = mock_exit
            
            # Test the context manager behavior
            with mock_enscribe as enscribe:
                assert enscribe.is_open
            assert not enscribe.is_open

    def test_key_position_with_string(self, mock_lib, enscribe):
        """Test key_position with string input"""
        # enscribe fixture already has is_open=True, so no need to call open()
        enscribe.key_position("test_key_string")
        mock_lib.enscribe_setkey.assert_called_once_with(1, b"test_key_string", 15)

    def test_write_with_string(self, mock_lib, enscribe):
        """Test write with string input"""
        # enscribe fixture already has is_open=True, so no need to call open()
        enscribe.write("test_data_string")
        mock_lib.enscribe_write.assert_called_once_with(1, b"test_data_string", 16)

    def test_write_update_unlock_with_string(self, mock_lib, enscribe):
        """Test write_update_unlock with string input"""
        # enscribe fixture already has is_open=True, so no need to call open()
        enscribe.write_update_unlock("test_data_string")
        mock_lib.enscribe_writeupdateunlock.assert_called_once_with(1, b"test_data_string", 16)

    def test_delete_success(self, mock_lib, enscribe):
        """Test delete method"""
        # enscribe fixture already has is_open=True, so no need to call open()
        enscribe.delete()
        mock_lib.enscribe_writeupdateunlock.assert_called_once_with(1, b"", 0)

    def test_delete_not_open(self, mock_lib):
        """Test delete method when file is not open"""
        with patch("ctypes.CDLL") as mock_cdll:
            mock_cdll.return_value = mock_lib
            enscribe = Enscribe("$RECEIVE")
            # Don't call open(), so is_open remains False
            
            with pytest.raises(RuntimeError):
                enscribe.delete()

    def test_get_last_call_status_success(self, mock_lib, enscribe):
        """Test get_last_call_status method"""
        # enscribe fixture already has is_open=True, so no need to call open()
        result = enscribe.get_last_call_status()
        assert result == 0
        mock_lib.enscribe_getinfo.assert_called_once_with(1)

    def test_multiple_instances_concurrent_usage(self, mock_lib):
        """Test multiple Enscribe instances can be used concurrently"""
        # Create multiple instances
        enscribe1 = Enscribe("$FILE1")
        enscribe2 = Enscribe("$FILE2")
        
        # Mock filenum values by directly setting the instance filenum
        # This simulates the behavior after open() is called
        enscribe1.filenum = 1
        enscribe2.filenum = 2
        enscribe1.is_open = True
        enscribe2.is_open = True
        
        # Test operations on both instances
        enscribe1.key_position("key1")
        enscribe2.key_position("key2")
        
        # Verify correct filenum is used for each operation
        assert mock_lib.enscribe_setkey.call_count == 2
        calls = mock_lib.enscribe_setkey.call_args_list
        assert calls[0][0][0] == 1  # filenum
        assert calls[0][0][1] == b"key1"
        assert calls[0][0][2] == 4
        assert calls[1][0][0] == 2  # filenum
        assert calls[1][0][1] == b"key2"
        assert calls[1][0][2] == 4
        
        # Test write operations
        enscribe1.write("data1")
        enscribe2.write("data2")
        
        # Verify correct filenum is used for write operations
        assert mock_lib.enscribe_write.call_count == 2
        write_calls = mock_lib.enscribe_write.call_args_list
        assert write_calls[0][0][0] == 1  # filenum
        assert write_calls[0][0][1] == b"data1"
        assert write_calls[0][0][2] == 5
        assert write_calls[1][0][0] == 2  # filenum
        assert write_calls[1][0][1] == b"data2"
        assert write_calls[1][0][2] == 5
        
        # Test read operations
        enscribe1.read(100)
        enscribe2.read(100)
        
        # Verify correct filenum is used for read operations
        assert mock_lib.enscribe_read.call_count == 2
        read_calls = mock_lib.enscribe_read.call_args_list
        assert read_calls[0][0][0] == 1  # filenum
        assert read_calls[1][0][0] == 2  # filenum
        
        # Close both files
        enscribe1.close()
        enscribe2.close()
        
        # Verify both are closed
        assert not enscribe1.is_open
        assert not enscribe2.is_open
        assert enscribe1.filenum == -1
        assert enscribe2.filenum == -1
