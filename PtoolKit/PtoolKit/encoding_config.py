"""
Encoding configuration for PtoolKit

NonStop server environments typically use SJIS (Shift-JIS) encoding,
so the default encoding is set to shift_jis.

The encoding can be changed using the PTOOLKIT_ENCODING environment variable.
Example: export PTOOLKIT_ENCODING=utf-8
"""

import os


def get_encoding():
    """
    Get encoding for NonStop server communication.
    
    Returns:
        str: Encoding name (default: 'shift_jis' for NonStop server)
    
    The encoding can be overridden by setting the PTOOLKIT_ENCODING
    environment variable.
    """
    return os.environ.get('PTOOLKIT_ENCODING', 'shift_jis')


# Default encoding for NonStop server (SJIS)
DEFAULT_ENCODING = 'shift_jis'

