import subprocess
import unittest
from unittest.mock import MagicMock, patch

from PtoolKit.tacl_tool import TACL


class TestTACL(unittest.TestCase):
    def setUp(self):
        """Test setup"""
        self.tacl = TACL()

    @patch("subprocess.run")
    def test_obey_success(self, mock_run):
        print("Running test_obey_success")
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = b"OK\nExecution completed\n"
        mock_result.stderr = b""
        mock_run.return_value = mock_result

        tacl = TACL()
        result = tacl.obey("test.obey")
        self.assertEqual(result, "OK\nExecution completed\n")
        mock_run.assert_called_once_with(
            ["gtacl", "-c", "obey test.obey"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False
        )
        print("test_obey_success completed successfully")

    @patch("subprocess.run")
    def test_obey_failure(self, mock_run):
        print("Running test_obey_failure")
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = b""
        mock_result.stderr = b"Error!"
        mock_run.return_value = mock_result

        tacl = TACL()
        with self.assertRaises(RuntimeError) as cm:
            tacl.obey("fail.obey")
        self.assertIn("TACL command execution failed", str(cm.exception))
        print("test_obey_failure completed successfully")

    @patch("subprocess.run", side_effect=Exception("subprocess error"))
    def test_obey_exception(self, mock_run):
        print("Running test_obey_exception")
        tacl = TACL()
        with self.assertRaises(RuntimeError) as cm:
            tacl.obey("exception.obey")
        self.assertIn("Exception during TACL command execution", str(cm.exception))
        print("test_obey_exception completed successfully")

    @patch("subprocess.run")
    def test_program_success(self, mock_run):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = b"OK_PROGRAM\nProgram executed successfully\n"
        mock_result.stderr = b""
        mock_run.return_value = mock_result

        tacl = TACL()
        # With arguments
        result = tacl.program("testprog", "arg1", "a b", "$HOME")
        self.assertEqual(result, "OK_PROGRAM\nProgram executed successfully\n")
        # Check if called with escaped arguments
        mock_run.assert_called_once_with([
            "gtacl",
            "-c",
            "testprog arg1 a b $HOME"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False)

    @patch("subprocess.run")
    def test_program_failure(self, mock_run):
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = b""
        mock_result.stderr = b"Program Error!"
        mock_run.return_value = mock_result

        tacl = TACL()
        with self.assertRaises(RuntimeError) as cm:
            tacl.program("failprog")
        self.assertIn("TACL program execution failed", str(cm.exception))

    @patch("subprocess.run", side_effect=Exception("subprocess error"))
    def test_program_exception(self, mock_run):
        tacl = TACL()
        with self.assertRaises(RuntimeError) as cm:
            tacl.program("exceptionprog", "a b")
        self.assertIn("Exception during TACL program execution", str(cm.exception))

    @patch("subprocess.run")
    def test_command_success(self, mock_run):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = b"WHO OK\nUser: testuser\n"
        mock_result.stderr = b""
        mock_run.return_value = mock_result

        tacl = TACL()
        result = tacl.command("WHO")
        self.assertEqual(result, "WHO OK\nUser: testuser\n")
        mock_run.assert_called_once_with(
            ["gtacl", "-c", "WHO"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False
        )

    @patch("subprocess.run")
    def test_command_failure(self, mock_run):
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = b""
        mock_result.stderr = b"Command Error!"
        mock_run.return_value = mock_result

        tacl = TACL()
        with self.assertRaises(RuntimeError) as cm:
            tacl.command("NGCMD")
        self.assertIn("TACL command execution failed", str(cm.exception))

    @patch("subprocess.run", side_effect=Exception("subprocess error"))
    def test_command_exception(self, mock_run):
        tacl = TACL()
        with self.assertRaises(RuntimeError) as cm:
            tacl.command("EXC")
        self.assertIn("Exception during TACL command execution", str(cm.exception))

    def test_escape_arg_string(self):
        """Test _escape_argument method with string input"""
        # Test normal string
        result = self.tacl._escape_argument("normal_string")
        self.assertEqual(result, "normal_string")
        
        # Test string with special characters
        result = self.tacl._escape_argument('test$"string')
        self.assertEqual(result, 'test\\$\\"string')
        
        # Test string with multiple special characters
        result = self.tacl._escape_argument('test$"string*?[]{}()|&;<>#!`\n\t\r')
        expected = 'test\\$\\"string\\*\\?\\[\\]\\{\\}\\(\\)\\|\\&\\;\\<\\>\\#\\!\\`\\\n\\\t\\\r'
        self.assertEqual(result, expected)

    def test_escape_arg_non_string(self):
        """Test _escape_argument method with non-string input"""
        # Test integer input
        result = self.tacl._escape_argument(123)
        self.assertEqual(result, "123")
        
        # Test float input
        result = self.tacl._escape_argument(45.67)
        self.assertEqual(result, "45.67")
        
        # Test boolean input
        result = self.tacl._escape_argument(True)
        self.assertEqual(result, "True")

    @patch("subprocess.run")
    def test_run_success(self, mock_run):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = b"MACRO_OK\nMacro executed successfully\n"
        mock_result.stderr = b""
        mock_run.return_value = mock_result

        tacl = TACL()
        result = tacl.run("test.macro")
        self.assertEqual(result, "MACRO_OK\nMacro executed successfully\n")
        mock_run.assert_called_once_with(
            ["gtacl", "-c", "run test.macro"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False
        )

    @patch("subprocess.run")
    def test_run_failure(self, mock_run):
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = b""
        mock_result.stderr = b"Macro Error!"
        mock_run.return_value = mock_result

        tacl = TACL()
        with self.assertRaises(RuntimeError) as cm:
            tacl.run("fail.macro")
        self.assertIn("TACL macro execution failed", str(cm.exception))

    @patch("subprocess.run", side_effect=Exception("subprocess error"))
    def test_run_exception(self, mock_run):
        tacl = TACL()
        with self.assertRaises(RuntimeError) as cm:
            tacl.run("exception.macro")
        self.assertIn("Exception during TACL macro execution", str(cm.exception))


if __name__ == "__main__":
    print("Starting TACL tests...")
    unittest.main()
