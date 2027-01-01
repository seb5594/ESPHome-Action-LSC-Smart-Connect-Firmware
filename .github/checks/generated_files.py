"""README.md, docs/devices.md, the device finder, the device lists of the custom firmware and the product lexicon are
generated. They have to match the device files and docs/products they come from."""
import subprocess
import sys

GENERATORS = (
    ("scripts/devices.py", "docs", "--check"),
    ("Action LSC Smart Connect Firmware/tools/product_database.py", "build", "--check"),
)

sys.exit(any([subprocess.run([sys.executable, *command]).returncode for command in GENERATORS]))
