# fix_windows.py
"""
Windows-specific fixes for Streamlit
"""
import sys
import asyncio
import warnings
import contextlib

def apply_windows_fixes():
    """Apply Windows-specific fixes for Streamlit"""
    if sys.platform != "win32":
        return
    
    # Suppress deprecation warnings for asyncio
    warnings.filterwarnings("ignore", category=DeprecationWarning, module="asyncio")
    
    # Fix for connection reset error
    try:
        with contextlib.suppress(Exception):
            if hasattr(asyncio, 'WindowsSelectorEventLoopPolicy'):
                # This is needed for Python 3.7-3.13
                # Will be deprecated in 3.16 but still works
                asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    except Exception:
        pass

# Apply fixes when imported
apply_windows_fixes()