"""
Application configuration
"""
import os
from pathlib import Path

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

LOG_DIR = Path(os.getenv("LOG_DIR", "/tmp/app/work/logs/bypass"))
