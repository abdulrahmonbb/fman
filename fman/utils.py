import os
from pathlib import Path
from datetime import datetime


def get_size_str(size_bytes: int) -> str:
    """Convert raw bytes to a human-readable string."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


def get_file_stats(path: Path) -> dict:
    """Return a dict of useful stats for a single file."""
    stat = path.stat()
    return {
        "name": path.name,
        "extension": path.suffix.lower() or "(none)",
        "size_bytes": stat.st_size,
        "size_str": get_size_str(stat.st_size),
        "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
        "path": path,
    }


def iter_files(directory: Path, recursive: bool = False):
    """Yield all files in a directory, optionally recursing into subdirs."""
    if recursive:
        for root, _, files in os.walk(directory, followlinks=False):
            for f in files:
                p = Path(root) / f
                if p.exists():
                    yield p
    else:
        for item in directory.iterdir():
            if item.is_file() and item.exists():
                yield item
