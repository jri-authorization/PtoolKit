import ctypes
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Add parent directory to Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, project_root)

from PtoolKit.tsmp_server import PathsendErrorInfo, TsmpServer


class TestTsmpServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Class-wide setup"""
        super().setUpClass()

    def setUp(self):
        """Setup for each test case"""
        # Create mock DLL
        self.mock_dll = MagicMock()

        # Mock setup for pathsend
        self.mock_response_ptr = (ctypes.c_char * 1024)()
        self.mock_dll.pathsend.return_value = ctypes.cast(
            self.mock_response_ptr, ctypes.POINTER(ctypes.c_char)
        )

        # Mock setup for pathsendInfo
        self.mock_error_info = PathsendErrorInfo(0, 0)
        self.mock_dll.pathsendInfo.return_value = self.mock_error_info

        # Patch mock
        self.patcher = patch("ctypes.CDLL", return_value=self.mock_dll)
        self.mock_cdll = self.patcher.start()

    def tearDown(self):
        """Cleanup for each test case"""
        # Stop patch
        self.patcher.stop()

    def test_mock_setup(self):
        """Verify mock setup is correct"""
        self.assertIsNotNone(self.mock_dll)
        self.assertIsNotNone(self.mock_response_ptr)
        self.assertIsNotNone(self.mock_error_info)
        self.assertIsNotNone(self.mock_cdll)

    def test_constructor(self):
        """Test constructor"""
        server = TsmpServer("PATHMON1", "SERVER1")
        self.assertEqual(server.pathmon_name, "PATHMON1")
        self.assertEqual(server.server_name, "SERVER1")
        self.assertEqual(server.timeout, -1)  # -1 = 無限待機（デフォルト）
        self.mock_cdll.assert_called_once()

    def test_constructor_invalid_pathmon_name(self):
        """Test with invalid pathmon_name type"""
        with self.assertRaises(TypeError):
            TsmpServer(123, "SERVER1")

    def test_constructor_invalid_server_name(self):
        """Test with invalid server_name type"""
        with self.assertRaises(TypeError):
            TsmpServer("PATHMON1", 123)

    def test_setTimeout(self):
        """Test setTimeout"""
        server = TsmpServer("PATHMON1", "SERVER1")
        server.setTimeout(5000)
        self.assertEqual(server.timeout, 5000)

    def test_setTimeout_infinite(self):
        """Test setTimeout(-1) for infinite wait"""
        server = TsmpServer("PATHMON1", "SERVER1")
        server.setTimeout(-1)
        self.assertEqual(server.timeout, -1)

    def test_setTimeout_invalid_value(self):
        """Test setTimeout with invalid values"""
        server = TsmpServer("PATHMON1", "SERVER1")
        with self.assertRaises(TypeError):
            server.setTimeout("invalid")
        with self.assertRaises(ValueError):
            server.setTimeout(-2)  # -1 のみ許容（無限待機）、-2 以下はエラー

    def test_service_success(self):
        """Test service method success case"""
        server = TsmpServer("$PM", "SERVER1")
        send_message = b"Hello, Server!"
        expected_response = b"Response from server"

        # Set mock response data
        response_buffer = (ctypes.c_char * len(expected_response))(*expected_response)

        def mock_pathsend_side_effect(*args):
            # Set actual_length (args[7] is c_short pointer passed by reference)
            actual_length = ctypes.cast(args[7], ctypes.POINTER(ctypes.c_short))
            actual_length.contents.value = len(expected_response)
            return ctypes.cast(response_buffer, ctypes.POINTER(ctypes.c_char))

        # Mock setup
        self.mock_dll.pathsend.side_effect = mock_pathsend_side_effect

        # Execute test
        response = server.service(send_message)

        # Verification
        self.assertEqual(response, expected_response)
        self.mock_dll.pathsend.assert_called_once()
        self.mock_dll.pathsendInfo.assert_called_once()

    def test_service_error(self):
        """Test service method error case"""
        server = TsmpServer("$PM", "SERVER1")
        send_message = b"Hello, Server!"

        # Set error information
        self.mock_error_info.pathsend_error = 233
        self.mock_error_info.file_system_error = 40

        # Execute test and verify error
        with self.assertRaises(RuntimeError) as cm:
            server.service(send_message)

        self.assertIn(
            "PATHSEND execution error: Pathsend=233, FileSystem=40", str(cm.exception)
        )
        self.mock_dll.pathsend.assert_called_once()
        self.mock_dll.pathsendInfo.assert_called_once()

    def test_service_invalid_message(self):
        """Test service method with invalid message type"""
        server = TsmpServer("PATHMON1", "SERVER1")
        with self.assertRaises(TypeError):
            server.service("not bytes")

    def test_service_null_response(self):
        """Test service method when response_ptr is Null"""
        server = TsmpServer("$PM", "SERVER1")
        send_message = b"Hello, Server!"

        # Configure to return Null pointer
        self.mock_dll.pathsend.return_value = None

        # Execute test and verify error
        with self.assertRaises(RuntimeError) as cm:
            server.service(send_message)

        self.assertIn(
            "PATHSEND execution error: Failed to get response message", str(cm.exception)
        )
        self.mock_dll.pathsend.assert_called_once()

    def test_service_with_max_response_length(self):
        """Test service method with maximum response length specified"""
        server = TsmpServer("$PM", "SERVER1")
        send_message = b"Hello, Server!"
        max_length = 2048
        expected_response = b"Response from server"

        # Set mock response data
        response_buffer = (ctypes.c_char * len(expected_response))(*expected_response)

        def mock_pathsend_side_effect(*args):
            # Verify max_response_length (args[6] is maximum response length)
            self.assertEqual(args[6], max_length)
            # Set actual_length
            actual_length = ctypes.cast(args[7], ctypes.POINTER(ctypes.c_short))
            actual_length.contents.value = len(expected_response)
            return ctypes.cast(response_buffer, ctypes.POINTER(ctypes.c_char))

        self.mock_dll.pathsend.side_effect = mock_pathsend_side_effect

        # Execute test
        response = server.service(send_message, max_response_length=max_length)

        # Verification
        self.assertEqual(response, expected_response)
        self.mock_dll.pathsend.assert_called_once()

    def test_pathsend_error_info_structure(self):
        """Test PathsendErrorInfo structure"""
        # Test structure initialization
        error_info = PathsendErrorInfo(233, 40)
        self.assertEqual(error_info.pathsend_error, 233)
        self.assertEqual(error_info.file_system_error, 40)

        # Check field types
        self.assertIsInstance(error_info.pathsend_error, int)
        self.assertIsInstance(error_info.file_system_error, int)

    def test_dll_load_error(self):
        """Test DLL load failure"""
        with patch("ctypes.CDLL", side_effect=OSError("DLL load failed")):
            with self.assertRaises(OSError) as cm:
                TsmpServer("$PM", "SERVER1")
            self.assertIn("DLL load failed", str(cm.exception))


def run_tests():
    """Function to run tests"""
    unittest.main(verbosity=2)


if __name__ == "__main__":
    run_tests()
