#!/usr/bin/env python3
"""Nova Launcher - Start the backend server."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from nova.config import NovaConfig
from nova.backend.server import main as start_server


def main():
    """Launch Nova assistant."""
    # Initialize configuration directories
    NovaConfig.initialize()

    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║        🌟 Nova – Neural Optimized Voice Assistant 🌟     ║
    ║        Your Multilingual AI Desktop Companion            ║
    ║                                                          ║
    ║   Languages: English | Hindi | Marathi                   ║
    ║   "Nova – Your Multilingual AI Desktop Companion."       ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)

    start_server()


if __name__ == "__main__":
    main()
