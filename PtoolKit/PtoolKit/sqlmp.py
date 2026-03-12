import os
import shutil
import subprocess
from typing import Dict, List, Optional, Union

from PtoolKit.tacl_tool import TACL
from PtoolKit.encoding_config import get_encoding


class SQLMP:
    """Class to execute SQL/MP queries on NonStop Server using SQLCI macro in Guardian environment"""

    def __init__(self):
        """Constructor for SQLMP class"""
        self.tacl = TACL()
        # Get the directory where this module is located
        self.module_dir = os.path.dirname(os.path.abspath(__file__))
        self.macro_template = os.path.join(
            self.module_dir, "macros", "sqlci_macro.tacl"
        )

    def execute(self, volume_subvolume: str, queries: Union[str, List[str]]) -> str:
        """
        Execute SQL/MP queries using SQLCI macro in Guardian environment

        Args:
            volume_subvolume (str): Volume/subvolume name for temporary file (e.g., '$VOLUME.SUBVOLUME')
            queries (Union[str, List[str]]): SQL/MP query or list of queries to execute

        Returns:
            str: SQLCI macro execution result

        Raises:
            RuntimeError: If failed to execute query
        """
        # Convert single query to list for uniform processing
        if isinstance(queries, str):
            queries = [queries]

        # Parse volume and subvolume
        original_volume_subvolume = volume_subvolume
        if volume_subvolume.startswith("$"):
            volume_subvolume = volume_subvolume[1:]  # Remove $ prefix

        parts = volume_subvolume.split(".")
        if len(parts) != 2:
            raise RuntimeError("Invalid volume/subvolume format: {}".format(volume_subvolume))

        volume, subvolume = parts
        temp_file = "'{}.SQLTMP'".format(volume_subvolume)
        temp_file2 = "{}.SQLTMP2".format(original_volume_subvolume)

        try:
            # 1. Copy template file for editing
            temp_local_file = "/tmp/{}.SQLTMP".format(volume_subvolume)
            shutil.copy2(self.macro_template, temp_local_file)

            # 2. Update the copied file with user queries
            with open(temp_local_file, "r", encoding="utf-8") as f:
                content = f.read()

            # Replace placeholder lines with actual queries
            query_lines = []
            for query in queries:
                query_lines.append("+ {}".format(query))

            # Replace placeholder lines
            lines = content.split("\n")
            updated_lines = []
            placeholder_count = 0
            for line in lines:
                if "----- Enter user-specified queries here -----" in line:
                    if placeholder_count < len(query_lines):
                        updated_lines.append(query_lines[placeholder_count])
                        placeholder_count += 1
                else:
                    updated_lines.append(line)

            # Write updated content back to file
            updated_content = "\n".join(updated_lines)
            with open(temp_local_file, "w", encoding="utf-8") as f:
                f.write(updated_content)

            # 3. Copy file to NonStop server Guardian environment using Linux cp command
            encoding = get_encoding()
            cp_command = ["cp", temp_local_file, "/G/{}/{}/SQLTMP".format(volume, subvolume)]
            cp_result = subprocess.run(cp_command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=False)

            if cp_result.returncode != 0:
                if isinstance(cp_result.stderr, bytes):
                    error_msg = cp_result.stderr.decode(encoding, errors='replace')
                else:
                    error_msg = cp_result.stderr if cp_result.stderr else "Unknown error"
                raise RuntimeError("cp command failed: {}".format(error_msg))

            # 4. Convert file format using CTOEDIT
            ctoedit_command = (
                "CTOEDIT ${}.{}.SQLTMP, ${}.{}.SQLTMP2".format(volume, subvolume, volume, subvolume)
            )
            ctoedit_result = self.tacl.command(ctoedit_command)

            # 5. Execute macro using run function
            run_result = self.tacl.run(temp_file2)

            # 6. Clean up NonStop server temporary files
            purge_command1 = "PURGE ${}.{}.SQLTMP".format(volume, subvolume)
            purge_result1 = self.tacl.command(purge_command1)

            purge_command2 = "PURGE ${}.{}.SQLTMP2".format(volume, subvolume)
            purge_result2 = self.tacl.command(purge_command2)

            # 7. Clean up local temporary file
            try:
                os.remove(temp_local_file)
            except Exception as cleanup_error:
                print("[DEBUG] Cleanup warning: {}".format(cleanup_error))

            # Return execution result
            return run_result

        except Exception as e:
            # Clean up local temporary file in case of error
            try:
                os.remove(temp_local_file)
            except Exception as cleanup_error:
                print("[DEBUG] Cleanup error after exception: {}".format(cleanup_error))

            raise RuntimeError("Failed to execute SQL/MP query: {}".format(str(e)))
