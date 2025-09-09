#!/usr/bin/env python3
"""
Meisel - A powerful PyMongo API base class

This package provides a base class for MongoDB operations with support for both
synchronous and asynchronous operations, including bulk retrieval with filtering.
"""

from .core import SomeObject, Meisel

__version__ = "1.0.0"
__author__ = "Nick Ostermayer"
__email__ = "nick@nickostermayer.com"

__all__ = ["SomeObject", "Meisel"]