import re
from pathlib import Path
from typing import Any


def test_readme_code_blocks() -> None:
    """Read README.md, parse out python code blocks, and execute them

    to ensure the documentation examples are always valid and working.
    """
    readme_path = Path(__file__).parent.parent / "README.md"
    content = readme_path.read_text(encoding="utf-8")

    # Find all ```python ... ``` code blocks
    pattern = re.compile(r"```python\n(.*?)\n```", re.DOTALL)
    code_blocks = pattern.findall(content)

    assert len(code_blocks) > 0, "No python code blocks found in README.md"

    for code in code_blocks:
        # Create a clean global dictionary for execution
        globals_dict: dict[str, Any] = {}
        # Execute code block, which will raise an error if any line is invalid
        exec(code, globals_dict)
