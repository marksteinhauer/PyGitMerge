"""
Allow running pygitmerge as a module: python -m pygitmerge
"""

from pygitmerge.main import cli_main

if __name__ == "__main__":
    cli_main()
