import sys
from pathlib import Path

# Add the parent directory to sys.path so routers can import parent modules
parent_dir = str(Path(__file__).parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
