# Make `import shared...` work in tests the same way it does inside Lambda,
# where src/ is the root of the deployment package.
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
