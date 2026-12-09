"""Check that substitutions are expanded in the HTML output of the smoke test.

Usage: python check_output.py <html output directory>
"""

import html
import re
import sys
from pathlib import Path

VERSION = "3.4.3"

page = Path(sys.argv[1]) / "index.html"
# Drop the tags, so that the text of a highlighted code block is contiguous.
text = html.unescape(re.sub(r"<[^>]+>", "", page.read_text(encoding="utf-8")))
source = page.read_text(encoding="utf-8")

errors = []
if "|ncs_version|" in text or "|ncs_version|" in source:
    errors.append("unexpanded |ncs_version| in the output")
if f"A substitution in text: {VERSION}." not in text:
    errors.append("substitution not expanded in text")
if f"--ncs-version v{VERSION} --shell" not in text:
    errors.append("substitution not expanded in the code block")
if f'href="https://nrfconnectdocs.nordicsemi.com/ncs/{VERSION}/nrf/"' not in source:
    errors.append("substitution not expanded in the link URI")

for error in errors:
    print(f"::error::{error}")
sys.exit(1 if errors else 0)
