"""
Utility functions for cli-anything-blender.
"""

import json
import sys
from typing import Dict, Any, Optional


def output_result(
    result: Dict[str, Any],
    json_mode: bool = False,
    quiet: bool = False,
) -> int:
    """Output result in appropriate format.

    Args:
        result: Result dictionary.
        json_mode: Output as JSON.
        quiet: Suppress success messages.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    success = result.get('success', True)

    if json_mode:
        print(json.dumps(result, indent=2))
    else:
        if not success:
            print(f"Error: {result.get('error', 'Unknown error')}", file=sys.stderr)
        elif not quiet:
            print(result.get('message', 'Success'))

    return 0 if success else 1


def parse_list(value: str, separator: str = ',') -> list:
    """Parse a comma-separated list.

    Args:
        value: String value.
        separator: List separator.

    Returns:
        List of values.
    """
    if not value:
        return []
    return [v.strip() for v in value.split(separator) if v.strip()]
