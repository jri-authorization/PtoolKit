import ctypes
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, call, patch

# Import the module to test
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from process import Process


class TestProcess(unittest.TestCase):
    """Test for Process class"""

    def create_mock_dll(self):
        """Create mock DLL"""
        mock_dll = MagicMock()

        # Setup process_open
        mock_dll.process_open = MagicMock()
        mock_dll.process_open.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_short)]
        mock_dll.process_open.restype = None

        # Setup process_write
        mock_dll.process_write = MagicMock()
        mock_dll.process_write.argtypes = [ctypes.c_short, ctypes.c_char_p, ctypes.c_short]
        mock_dll.process_write.restype = None

        # Setup process_writeread
        mock_dll.process_writeread = MagicMock()
        mock_dll.process_writeread.argtypes = [
            ctypes.c_short,
            ctypes.c_char_p,
            ctypes.c_short,
            ctypes.c_short,
            ctypes.POINTER(ctypes.c_ushort),
        ]
        mock_dll.process_writeread.restype = ctypes.c_void_p
        
        # Create response buffer that will be kept in scope
        response_data = b"Response"
        response_buffer = (ctypes.c_char * len(response_data))(*response_data)
        
        # Setup side effect to set actual_response_length
        def mock_writeread_side_effect(filenum, message, message_len, max_len, actual_len_ptr):
            # Set actual_response_length
            actual_len = ctypes.cast(actual_len_ptr, ctypes.POINTER(ctypes.c_ushort))
            actual_len.contents.value = len(response_data)
            # Return pointer to response data
            return ctypes.cast(response_buffer, ctypes.c_void_p)
        
        mock_dll.process_writeread.side_effect = mock_writeread_side_effect
        # Keep reference to buffer to prevent garbage collection
        mock_dll._response_buffer = response_buffer

        # Setup process_free_buffer
        mock_dll.process_free_buffer = MagicMock()
        mock_dll.process_free_buffer.argtypes = [ctypes.c_char_p]
        mock_dll.process_free_buffer.restype = None

        # Setup process_close
        mock_dll.process_close = MagicMock()
        mock_dll.process_close.argtypes = [ctypes.c_short]
        mock_dll.process_close.restype = None

        return mock_dll

    def setUp(self):
        """Test setup"""
        self.process_name = "$PM.TEST"
        self.dll_path = os.path.join(
            os.path.dirname(__file__), "..", "dll", "jriext.so"
        )

        # Start patches
        self.addCleanup(patch.stopall)
        self.mock_join = patch("os.path.join").start()
        self.mock_cdll = patch("ctypes.CDLL").start()

        # Mock setup
        self.mock_join.return_value = self.dll_path
        self.mock_dll = self.create_mock_dll()
        self.mock_cdll.return_value = self.mock_dll

    def test_init_success(self):
        """Test constructor success case"""
        # Execute test
        process = Process(self.process_name)

        # Verification
        self.assertEqual(process.process_name, self.process_name)
        self.assertIsNotNone(process.dll)

        # Verify os.path.join call
        # The actual call may use normalized paths, so check that it was called with correct pattern
        self.assertTrue(self.mock_join.called)
        call_args = self.mock_join.call_args[0]
        # Check that the last two arguments are "dll" and "jriext.so"
        self.assertEqual(call_args[-2], "dll")
        self.assertEqual(call_args[-1], "jriext.so")

        # Verify ctypes.CDLL call
        self.mock_cdll.assert_called_once_with(self.dll_path)

        # Verify DLL function types are set correctly
        self.assertEqual(process.dll.process_open.argtypes, [ctypes.c_char_p, ctypes.POINTER(ctypes.c_short)])
        self.assertEqual(process.dll.process_open.restype, None)

        self.assertEqual(
            process.dll.process_write.argtypes, [ctypes.c_short, ctypes.c_char_p, ctypes.c_short]
        )
        self.assertEqual(process.dll.process_write.restype, None)

        self.assertEqual(
            process.dll.process_writeread.argtypes,
            [ctypes.c_short, ctypes.c_char_p, ctypes.c_short, ctypes.c_short, ctypes.POINTER(ctypes.c_ushort)],
        )
        self.assertEqual(process.dll.process_writeread.restype, ctypes.c_void_p)

        self.assertEqual(process.dll.process_free_buffer.argtypes, [ctypes.c_void_p])
        self.assertEqual(process.dll.process_free_buffer.restype, None)

        self.assertEqual(process.dll.process_close.argtypes, [ctypes.c_short])
        self.assertEqual(process.dll.process_close.restype, None)

    def test_init_dll_load_failure(self):
        """Test DLL load failure"""
        # Mock setup
        self.mock_cdll.side_effect = Exception("Test error")

        # Execute test and verify
        with self.assertRaises(RuntimeError) as cm:
            Process(self.process_name)
        self.assertIn("Failed to load jriext.so", str(cm.exception))

        # Verify os.path.join call - check that it was called with correct pattern
        self.assertTrue(self.mock_join.called)
        call_args = self.mock_join.call_args[0]
        self.assertEqual(call_args[1], "dll")
        self.assertEqual(call_args[2], "jriext.so")

        # Verify ctypes.CDLL call
        self.mock_cdll.assert_called_once_with(self.dll_path)

    def test_open(self):
        """Test process open"""
        # Create Process instance
        process = Process(self.process_name)

        # Execute test
        process.open()

        # Verification
        process.dll.process_open.assert_called_once()
        call_args = process.dll.process_open.call_args[0]
        self.assertEqual(call_args[0], self.process_name.encode("utf-8"))
        self.assertEqual(process.filenum, -1)  # Mock returns -1

    def test_write_success(self):
        """Test message send success"""
        # Create Process instance
        process = Process(self.process_name)
        test_message = b"Test message"

        # Execute test
        process.write(test_message)

        # Verification
        process.dll.process_write.assert_called_once_with(
            -1, test_message, len(test_message)
        )

    def test_write_invalid_message_type(self):
        """Test invalid message type"""
        # Create Process instance
        process = Process(self.process_name)

        # Execute test and verify - now accepts both bytes and str, so test with invalid type
        with self.assertRaises(TypeError) as cm:
            process.write(123)  # Invalid type (int)
        self.assertIn("bytes or str", str(cm.exception))

    def test_service_success(self):
        """Test message send/receive success"""
        # Create Process instance
        process = Process(self.process_name)
        test_message = b"Test message"

        # Execute test
        response = process.service(test_message)

        # Verification
        self.assertEqual(response, b"Response")
        # Verify process_writeread was called with correct parameters including actual_response_length
        process.dll.process_writeread.assert_called_once()
        call_args = process.dll.process_writeread.call_args[0]
        self.assertEqual(call_args[0], -1)  # filenum
        self.assertEqual(call_args[1], test_message)  # message
        self.assertEqual(call_args[2], len(test_message))  # message_length
        self.assertEqual(call_args[3], 1024)  # max_response_length
        # Verify actual_response_length is a pointer (ctypes.byref was used)
        # The 5th argument should be a pointer passed by reference
        self.assertEqual(len(call_args), 5)  # Verify 5 arguments were passed
        # The actual_response_length parameter should be present (it's a ctypes pointer)
        self.assertIsNotNone(call_args[4])
        # Verify memory free is called
        process.dll.process_free_buffer.assert_called_once()

    def test_service_invalid_message_type(self):
        """Test invalid message type"""
        # Create Process instance
        process = Process(self.process_name)

        # Execute test and verify - now accepts both bytes and str, so test with invalid type
        with self.assertRaises(TypeError) as cm:
            process.service(123)  # Invalid type (int)
        self.assertIn("bytes or str", str(cm.exception))

    def test_service_custom_response_length(self):
        """Test custom response length"""
        # Create Process instance
        process = Process(self.process_name)
        test_message = b"Test message"
        custom_length = 2048

        # Execute test
        response = process.service(test_message, max_response_length=custom_length)

        # Verification
        self.assertEqual(response, b"Response")
        # Verify process_writeread was called with correct parameters including actual_response_length
        process.dll.process_writeread.assert_called_once()
        call_args = process.dll.process_writeread.call_args[0]
        self.assertEqual(call_args[0], -1)  # filenum
        self.assertEqual(call_args[1], test_message)  # message
        self.assertEqual(call_args[2], len(test_message))  # message_length
        self.assertEqual(call_args[3], custom_length)  # max_response_length
        # Verify actual_response_length is a pointer (ctypes.byref was used)
        # The 5th argument should be a pointer passed by reference
        self.assertEqual(len(call_args), 5)  # Verify 5 arguments were passed
        # The actual_response_length parameter should be present (it's a ctypes pointer)
        self.assertIsNotNone(call_args[4])
        # Verify memory free is called
        process.dll.process_free_buffer.assert_called_once()

    def test_service_failure(self):
        """Test message send/receive failure"""
        # Create Process instance
        process = Process(self.process_name)

        # Mock setup - override side_effect to return None
        def mock_writeread_failure(filenum, message, message_len, max_len, actual_len_ptr):
            return None
        
        process.dll.process_writeread.side_effect = mock_writeread_failure

        # Execute test and verify
        with self.assertRaises(RuntimeError):
            process.service(b"Test message")

        # Verify memory free is not called on failure
        process.dll.process_free_buffer.assert_not_called()

    def test_close(self):
        """Test process close"""
        # Create Process instance
        process = Process(self.process_name)
        
        # Set filenum to simulate open state
        process.filenum = 1

        # Execute test
        process.close()

        # Verification
        process.dll.process_close.assert_called_once_with(1)
        self.assertEqual(process.filenum, -1)

    def test_multiple_instances_concurrent_usage(self):
        """Test multiple Process instances can be used concurrently"""
        # Create multiple instances
        process1 = Process("$PROC1")
        process2 = Process("$PROC2")
        
        # Mock filenum values by directly setting the instance filenum
        # This simulates the behavior after open() is called
        process1.filenum = 1
        process2.filenum = 2
        
        # Test operations on both instances
        process1.write(b"message1")
        process2.write(b"message2")
        
        # Verify correct filenum is used for each operation
        # Since both instances share the same mock, check total calls and individual call args
        self.assertEqual(process1.dll.process_write.call_count, 2)
        calls = process1.dll.process_write.call_args_list
        self.assertEqual(calls[0][0][0], 1)  # process1 filenum
        self.assertEqual(calls[0][0][1], b"message1")
        self.assertEqual(calls[0][0][2], 8)
        self.assertEqual(calls[1][0][0], 2)  # process2 filenum
        self.assertEqual(calls[1][0][1], b"message2")
        self.assertEqual(calls[1][0][2], 8)
        
        # Test service operations
        response1 = process1.service(b"service1")
        response2 = process2.service(b"service2")
        
        # Verify correct filenum is used for service operations
        self.assertEqual(process1.dll.process_writeread.call_count, 2)
        service_calls = process1.dll.process_writeread.call_args_list
        self.assertEqual(service_calls[0][0][0], 1)  # process1 filenum
        self.assertEqual(service_calls[0][0][1], b"service1")
        self.assertEqual(service_calls[0][0][2], 8)
        self.assertEqual(service_calls[0][0][3], 1024)
        # Verify actual_response_length is a pointer (ctypes.byref was used)
        self.assertEqual(len(service_calls[0][0]), 5)  # Verify 5 arguments were passed
        self.assertIsNotNone(service_calls[0][0][4])  # actual_response_length should be present
        self.assertEqual(service_calls[1][0][0], 2)  # process2 filenum
        self.assertEqual(service_calls[1][0][1], b"service2")
        self.assertEqual(service_calls[1][0][2], 8)
        self.assertEqual(service_calls[1][0][3], 1024)
        # Verify actual_response_length is a pointer (ctypes.byref was used)
        self.assertEqual(len(service_calls[1][0]), 5)  # Verify 5 arguments were passed
        self.assertIsNotNone(service_calls[1][0][4])  # actual_response_length should be present
        
        # Close both processes
        process1.close()
        process2.close()
        
        # Verify both are closed
        self.assertEqual(process1.filenum, -1)
        self.assertEqual(process2.filenum, -1)
        self.assertEqual(process1.dll.process_close.call_count, 2)
        close_calls = process1.dll.process_close.call_args_list
        self.assertEqual(close_calls[0][0][0], 1)  # process1 filenum
        self.assertEqual(close_calls[1][0][0], 2)  # process2 filenum


if __name__ == "__main__":
    unittest.main()
