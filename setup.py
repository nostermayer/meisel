#!/usr/bin/env python3
"""
Setup configuration for the Meisel PyMongo API Base Class package.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="meisel",
    version="1.0.0",
    author="Nick Ostermayer",
    author_email="nick@nickostermayer.com",
    description="A powerful PyMongo API base class with sync/async operations",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/nostermayer/meisel",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Database",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.7",
    install_requires=[
        "pymongo>=4.0.0",
        "motor>=3.0.0",
        "dnspython>=2.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=8.0.0",
            "pytest-asyncio>=1.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    keywords="mongodb pymongo async database orm api",
    project_urls={
        "Bug Reports": "https://github.com/your-username/meisel/issues",
        "Source": "https://github.com/your-username/meisel",
        "Documentation": "https://github.com/your-username/meisel#readme",
    },
)