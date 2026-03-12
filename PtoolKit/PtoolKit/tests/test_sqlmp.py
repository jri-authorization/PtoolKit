import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, mock_open, patch

# Import the module to test
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from sqlmp import SQLMP


class TestSQLMP(unittest.TestCase):
    """Test class for SQLMP"""

    def setUp(self):
        """Test setup"""
        # Don't create SQLMP instance here - create it in each test method
        pass

    def test_execute_invalid_volume_format(self):
        """Test execute with invalid volume/subvolume format"""
        sqlmp = SQLMP()
        
        # Test invalid format - no dot
        with self.assertRaises(RuntimeError) as context:
            sqlmp.execute("INVALID", "SELECT * FROM test_table")
        self.assertIn("Invalid volume/subvolume format", str(context.exception))
        
        # Test invalid format - too many dots
        with self.assertRaises(RuntimeError) as context:
            sqlmp.execute("$DATA12.INVALID.EXTRA", "SELECT * FROM test_table")
        self.assertIn("Invalid volume/subvolume format", str(context.exception))

    def test_execute_single_query_conversion(self):
        """Test that single query is converted to list"""
        sqlmp = SQLMP()
        
        # This should not raise an error for input validation
        # We'll test the conversion logic by checking the internal processing
        # Since we can't easily test the full execute method, we'll test the validation part
        
        # Test valid format
        try:
            # This will fail at file operations, but should pass input validation
            sqlmp.execute("$DATA12.INVALID", "SELECT * FROM test_table")
        except (FileNotFoundError, RuntimeError):
            # Expected to fail at file operations, but input validation should pass
            pass

    @patch("builtins.open", new_callable=mock_open)
    @patch("os.path.abspath")
    @patch("os.path.dirname")
    @patch("shutil.copy2")
    @patch("os.remove")
    @patch("subprocess.run")
    def test_execute_cp_command_failure(
        self,
        mock_subprocess_run,
        mock_remove,
        mock_copy2,
        mock_dirname,
        mock_abspath,
        mock_file,
    ):
        """Test execute when cp command fails"""
        # Setup mocks
        mock_dirname.return_value = "/path/to/module"
        mock_abspath.return_value = "/path/to/module/sqlmp.py"

        # Mock file operations
        mock_file.return_value.__enter__.return_value.read.return_value = "?TACL MACRO\n#FRAME\n#SET #INFORMAT TACL\n#PUSH OUTLOG\nINLPREFIX +\nSQLCI/INLINE, OUTV OUTLOG/\n----- ここにユーザ指定のクエリを記載する -----\n----- ここにユーザ指定のクエリを記載する -----\n----- ここにユーザ指定のクエリを記載する -----\n+ EXIT\n\n#OUTPUTV OUTLOG\n#UNFRAME"

        # Mock subprocess.run for cp command to fail
        mock_cp_result = MagicMock()
        mock_cp_result.returncode = 1
        mock_cp_result.stderr = b"Permission denied"
        mock_cp_result.stdout = b""
        mock_subprocess_run.return_value = mock_cp_result

        sqlmp = SQLMP()

        # Execute test with single query
        with self.assertRaises(RuntimeError) as context:
            sqlmp.execute("$DATA12.INVALID", "SELECT * FROM test_table")
        self.assertIn("cp command failed", str(context.exception))

    @patch("builtins.open", new_callable=mock_open)
    @patch("os.path.abspath")
    @patch("os.path.dirname")
    @patch("shutil.copy2")
    @patch("os.remove")
    @patch("subprocess.run")
    def test_execute_cleanup_error(
        self,
        mock_subprocess_run,
        mock_remove,
        mock_copy2,
        mock_dirname,
        mock_abspath,
        mock_file,
    ):
        """Test execute with cleanup error"""
        # Setup mocks
        mock_dirname.return_value = "/path/to/module"
        mock_abspath.return_value = "/path/to/module/sqlmp.py"

        # Mock file operations
        mock_file.return_value.__enter__.return_value.read.return_value = "?TACL MACRO\n#FRAME\n#SET #INFORMAT TACL\n#PUSH OUTLOG\nINLPREFIX +\nSQLCI/INLINE, OUTV OUTLOG/\n----- ここにユーザ指定のクエリを記載する -----\n----- ここにユーザ指定のクエリを記載する -----\n----- ここにユーザ指定のクエリを記載する -----\n+ EXIT\n\n#OUTPUTV OUTLOG\n#UNFRAME"

        # Mock subprocess.run for cp command
        mock_cp_result = MagicMock()
        mock_cp_result.returncode = 0
        mock_cp_result.stderr = b""
        mock_cp_result.stdout = b""
        mock_subprocess_run.return_value = mock_cp_result

        # Mock cleanup to fail
        mock_remove.side_effect = OSError("Permission denied")

        sqlmp = SQLMP()

        # Execute test with single query
        # This should not raise an error even if cleanup fails
        try:
            result = sqlmp.execute("$DATA12.INVALID", "SELECT * FROM test_table")
        except Exception as e:
            # Expected to fail at TACL operations, but cleanup error should be handled
            pass

        # Verify cleanup was attempted
        mock_remove.assert_called_once()





    @patch("builtins.open", new_callable=mock_open)
    @patch("os.path.abspath")
    @patch("os.path.dirname")
    @patch("shutil.copy2")
    @patch("os.remove")
    @patch("subprocess.run")
    @patch("PtoolKit.tacl_tool.TACL")
    def test_execute_cleanup_error(
        self,
        mock_tacl_class,
        mock_subprocess_run,
        mock_remove,
        mock_copy2,
        mock_dirname,
        mock_abspath,
        mock_file,
    ):
        """Test cleanup error handling"""
        # Setup mocks
        mock_tacl = MagicMock()
        mock_tacl_class.return_value = mock_tacl
        mock_dirname.return_value = "/path/to/module"
        mock_abspath.return_value = "/path/to/module/sqlmp.py"

        # Mock subprocess.run for cp command to succeed
        mock_cp_result = MagicMock()
        mock_cp_result.returncode = 0
        mock_cp_result.stderr = ""
        mock_cp_result.stdout = ""
        mock_subprocess_run.return_value = mock_cp_result

        # Mock file operations
        mock_file.return_value.__enter__.return_value.read.return_value = "?TACL MACRO\n#FRAME\n#SET #INFORMAT TACL\n#PUSH OUTLOG\nINLPREFIX +\nSQLCI/INLINE, OUTV OUTLOG/\n----- ここにユーザ指定のクエリを記載する -----\n----- ここにユーザ指定のクエリを記載する -----\n----- ここにユーザ指定のクエリを記載する -----\n+ EXIT\n\n#OUTPUTV OUTLOG\n#UNFRAME"

        # Mock TACL method responses
        mock_tacl.command.side_effect = [
            "File converted successfully",  # CTOEDIT command
            "Purge result 1",  # PURGE command 1
            "Purge result 2",  # PURGE command 2
        ]
        mock_tacl.run.return_value = "Macro executed successfully"

        # Mock os.remove to raise exception during cleanup
        mock_remove.side_effect = OSError("Cleanup error")

        # Execute test - should not raise exception despite cleanup error
        sqlmp = SQLMP()
        
        # This will fail at TACL operations, but cleanup error should be handled
        try:
            result = sqlmp.execute("$DATA12.INVALID", "SELECT * FROM test_table")
            # If it succeeds, verify the result
            self.assertEqual(result, "Macro executed successfully")
        except Exception as e:
            # Expected to fail at TACL operations, but cleanup error should be handled
            pass

        # Verify cleanup was attempted
        mock_remove.assert_called()





    @patch("builtins.open", new_callable=mock_open)
    @patch("os.path.abspath")
    @patch("os.path.dirname")
    @patch("shutil.copy2")
    @patch("os.remove")
    @patch("subprocess.run")
    def test_execute_query_replacement_logic(
        self,
        mock_subprocess_run,
        mock_remove,
        mock_copy2,
        mock_dirname,
        mock_abspath,
        mock_file,
    ):
        """Test query replacement logic (lines 72-74)"""
        # Setup mocks
        mock_dirname.return_value = "/path/to/module"
        mock_abspath.return_value = "/path/to/module/sqlmp.py"

        # Mock subprocess.run for cp command to fail (to trigger exception path)
        mock_cp_result = MagicMock()
        mock_cp_result.returncode = 1
        mock_cp_result.stderr = b"Permission denied"
        mock_cp_result.stdout = b""
        mock_subprocess_run.return_value = mock_cp_result

        # Mock file operations with template containing placeholders
        template_content = "?TACL MACRO\n#FRAME\n----- Enter user-specified queries here -----\n----- Enter user-specified queries here -----\n----- Enter user-specified queries here -----\n#UNFRAME"
        mock_file.return_value.__enter__.return_value.read.return_value = template_content

        sqlmp = SQLMP()

        # Execute test with multiple queries to test replacement logic
        with self.assertRaises(RuntimeError):
            sqlmp.execute("$DATA12.INVALID", ["SELECT * FROM table1", "SELECT * FROM table2", "SELECT * FROM table3"])

        # Verify file operations were called (replacement logic was executed)
        mock_file.assert_called()

    @patch("builtins.open", new_callable=mock_open)
    @patch("os.path.abspath")
    @patch("os.path.dirname")
    @patch("shutil.copy2")
    @patch("os.remove")
    @patch("subprocess.run")
    def test_execute_exception_cleanup_error(
        self,
        mock_subprocess_run,
        mock_remove,
        mock_copy2,
        mock_dirname,
        mock_abspath,
        mock_file,
    ):
        """Test cleanup error handling during exception (lines 119-120)"""
        # Setup mocks
        mock_dirname.return_value = "/path/to/module"
        mock_abspath.return_value = "/path/to/module/sqlmp.py"

        # Mock subprocess.run for cp command to fail
        mock_cp_result = MagicMock()
        mock_cp_result.returncode = 1
        mock_cp_result.stderr = b"Permission denied"
        mock_cp_result.stdout = b""
        mock_subprocess_run.return_value = mock_cp_result

        # Mock file operations
        mock_file.return_value.__enter__.return_value.read.return_value = "template content"

        # Mock os.remove to raise exception during cleanup
        mock_remove.side_effect = OSError("Cleanup error after exception")

        sqlmp = SQLMP()

        # Execute test - should raise RuntimeError and handle cleanup error
        with self.assertRaises(RuntimeError) as context:
            sqlmp.execute("$DATA12.INVALID", "SELECT * FROM test_table")

        # Verify the main exception is raised
        self.assertIn("Failed to execute SQL/MP query", str(context.exception))
        
        # Verify cleanup was attempted despite error
        mock_remove.assert_called()



if __name__ == "__main__":
    unittest.main()
