"""Setup configuration for cli-anything-blender package."""

from setuptools import setup, find_namespace_packages

setup(
    name="cli-anything-blender",
    version="0.1.0",
    description="CLI harness for Blender - programmatic 3D scene manipulation",
    author="CLI-Anything",
    author_email="cli-anything@example.com",
    url="https://github.com/cli-anything/blender",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    python_requires=">=3.10",
    install_requires=[
        "click>=8.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "cli-anything-blender=cli_anything.blender.blender_cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
