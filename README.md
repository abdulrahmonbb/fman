[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "fman"
version = "0.1.0"
description = "A CLI tool to scan, organize, and clean up files"
requires-python = ">=3.10"
dependencies = [
    "typer>=0.12",
    "rich>=13",
]

[project.scripts]
fman = "fman.main:app"

[tool.setuptools.packages.find]
where = ["."]
include = ["fman*"]
