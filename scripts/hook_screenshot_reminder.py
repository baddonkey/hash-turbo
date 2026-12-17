"""Screenshot reminder hook: nudge when a QML file was changed.

Cross-platform — invoked from .github/hooks/screenshot-reminder.json.
"""

from __future__ import annotations

import json
import re
import sys


def main() -> None:
    event = json.load(sys.stdin)
    tool_result = event["toolResult"]["textResultForLlm"]
    match = re.search(
        r'src/hash_turbo/gui/qml/[^\s"]+\.qml(?![\w.-])',
        tool_result.replace("\\", "/"),
    )
    if match:
        print(json.dumps({
            "additionalContext": (
                "QML file changed \u2014 consider regenerating documentation "
                "screenshots with @screenshot-docs."
            ),
        }))


if __name__ == "__main__":
    main()
