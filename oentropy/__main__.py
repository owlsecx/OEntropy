from .deps import sys
from .entry_point import main

if __name__ == "__main__":
    sys.exit(main() or 0)
