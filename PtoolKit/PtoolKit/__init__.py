"""
PtoolKit package
"""

import os
import sys

# Add current directory to path for direct imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from PtoolKit.current import Current
    from PtoolKit.enscribe import Enscribe
    from PtoolKit.process import Process
    from PtoolKit.receive import RECEIVE
    from PtoolKit.sqlmp import SQLMP
    from PtoolKit.tacl_tool import TACL
    from PtoolKit.tsmp_server import PathsendErrorInfo, TsmpServer
except ImportError as e:
    print("Import error in __init__.py: {}".format(e))
    # Fallback: try relative imports
    try:
        from .current import Current
        from .enscribe import Enscribe
        from .process import Process
        from .receive import RECEIVE
        from .sqlmp import SQLMP
        from .tacl_tool import TACL
        from .tsmp_server import PathsendErrorInfo, TsmpServer
    except ImportError as e2:
        print("Relative import also failed: {}".format(e2))
        raise

__version__ = "1.0.0"
__all__ = [
    "TsmpServer",
    "PathsendErrorInfo",
    "RECEIVE",
    "Enscribe",
    "Process",
    "Current",
    "SQLMP",
    "TACL",
]
