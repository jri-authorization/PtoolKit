import re
import shlex
import subprocess

from PtoolKit.encoding_config import get_encoding


class TACL:
    """
    Class for executing TACL commands (Obey files and programs) in NonStop server OSS environment.
    """

    def obey(self, obey_file):
        """
        Execute the specified Obey file using gtacl and return the result.
        Args:
            obey_file (str): Path to the Obey file to execute
        Returns:
            str: Command output (stdout only)
        Raises:
            RuntimeError: When execution fails
        """
        try:
            command = "obey " + obey_file
            # Use bytes mode to get raw output, then decode with SJIS encoding
            encoding = get_encoding()
            result = subprocess.run(
                ["gtacl", "-c", command], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False
            )
            if result.returncode != 0:
                if isinstance(result.stderr, bytes):
                    error_msg = result.stderr.decode(encoding, errors='replace')
                else:
                    error_msg = result.stderr if result.stderr else "Unknown error"
                raise RuntimeError("TACL command execution failed: {}".format(error_msg))
            # Decode output using configured encoding (default: shift_jis for NonStop server)
            if isinstance(result.stdout, bytes):
                return result.stdout.decode(encoding, errors='replace')
            else:
                return result.stdout
        except Exception as e:
            raise RuntimeError("Exception during TACL command execution: {}".format(e))

    def program(self, program_file, *args):
        """
        Execute the specified program file using gtacl and return the result.
        Args:
            program_file (str): Path to the program file to execute
            *args: Arguments to pass to the program (no escape processing)
        Returns:
            str: Command output (stdout only)
        Raises:
            RuntimeError: When execution fails
        """
        try:
            command = program_file
            if args:
                command += " " + " ".join(str(arg) for arg in args)
            # Use bytes mode to get raw output, then decode with SJIS encoding
            encoding = get_encoding()
            result = subprocess.run(
                ["gtacl", "-c", command], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False
            )
            if result.returncode != 0:
                if isinstance(result.stderr, bytes):
                    error_msg = result.stderr.decode(encoding, errors='replace')
                else:
                    error_msg = result.stderr if result.stderr else "Unknown error"
                raise RuntimeError("TACL program execution failed: {}".format(error_msg))
            # Decode output using configured encoding (default: shift_jis for NonStop server)
            if isinstance(result.stdout, bytes):
                return result.stdout.decode(encoding, errors='replace')
            else:
                return result.stdout
        except Exception as e:
            raise RuntimeError("Exception during TACL program execution: {}".format(e))

    def command(self, command_str):
        """
        Execute NonStop server specific commands using gtacl and return the result.
        Args:
            command_str (str): Command string to execute
        Returns:
            str: Command output (stdout only)
        Raises:
            RuntimeError: When execution fails
        """
        try:
            # Use bytes mode to get raw output, then decode with SJIS encoding
            encoding = get_encoding()
            result = subprocess.run(
                ["gtacl", "-c", command_str], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False
            )
            if result.returncode != 0:
                if isinstance(result.stderr, bytes):
                    error_msg = result.stderr.decode(encoding, errors='replace')
                else:
                    error_msg = result.stderr if result.stderr else "Unknown error"
                raise RuntimeError("TACL command execution failed: {}".format(error_msg))
            # Decode output using configured encoding (default: shift_jis for NonStop server)
            if isinstance(result.stdout, bytes):
                return result.stdout.decode(encoding, errors='replace')
            else:
                return result.stdout
        except Exception as e:
            raise RuntimeError("Exception during TACL command execution: {}".format(e))

    def run(self, macro_file):
        """
        Execute the specified macro file using gtacl and return the result.
        Args:
            macro_file (str): Path to the macro file to execute
        Returns:
            str: Command output (stdout only)
        Raises:
            RuntimeError: When execution fails
        """
        try:
            command = "run " + macro_file
            # Use bytes mode to get raw output, then decode with SJIS encoding
            encoding = get_encoding()
            result = subprocess.run(
                ["gtacl", "-c", command], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False
            )
            if result.returncode != 0:
                if isinstance(result.stderr, bytes):
                    error_msg = result.stderr.decode(encoding, errors='replace')
                else:
                    error_msg = result.stderr if result.stderr else "Unknown error"
                raise RuntimeError("TACL macro execution failed: {}".format(error_msg))
            # Decode output using configured encoding (default: shift_jis for NonStop server)
            if isinstance(result.stdout, bytes):
                return result.stdout.decode(encoding, errors='replace')
            else:
                return result.stdout
        except Exception as e:
            raise RuntimeError("Exception during TACL macro execution: {}".format(e))

    def _escape_argument(self, arg):
        """
        Perform escape processing for program arguments.
        Escape characters that require escaping in POSIX environment using backslash.
        Args:
            arg (str): Argument to escape
        Returns:
            str: Escaped argument
        """
        if not isinstance(arg, str):
            arg = str(arg)
        # Characters that need escaping
        escape_chars = r'$"\'*?[]{}()|&;<>#!`'
        escaped = ""
        for c in arg:
            if c in escape_chars:
                escaped += "\\" + c
            elif c == '\n':
                escaped += "\\\n"
            elif c == '\t':
                escaped += "\\\t"
            elif c == '\r':
                escaped += "\\\r"
            else:
                escaped += c
        return escaped
