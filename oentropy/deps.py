from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
import struct
import threading
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
try:
    import tkinter as tk
    import tkinter.font as tkfont
    from tkinter import filedialog, messagebox, scrolledtext, ttk
except ImportError:
    tk = None
    tkfont = None
    filedialog = None
    messagebox = None
    scrolledtext = None
    ttk = None
