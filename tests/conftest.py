# tests/conftest.py
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "local_data: tests requiring external mind-palace canonical record or pre-existing local out/ artifacts",
    )
    config.addinivalue_line(
        "markers",
        "meta: meta-tests that invoke pytest recursively",
    )
