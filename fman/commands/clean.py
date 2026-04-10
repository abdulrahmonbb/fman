import shutil
import typer
from pathlib import Path
from rich.console import Console
from fman.utils import get_size_str

app = typer.Typer()
console = Console()

JUNK_FILENAMES = {
    ".DS_Store", ".DS_store", "Thumbs.db", "desktop.ini",
    ".Spotlight-V100", ".Trashes", ".fseventsd",
    "ehthumbs.db", ".localized",
}

JUNK_EXTENSIONS = {
    ".pyc", ".pyo", ".pyd", ".log", ".tmp",
    ".temp", ".bak", ".swp", ".swo",
}

JUNK_DIRNAMES = {
    "__pycache__", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", "node_modules", ".cache",
}


def is_junk(path: Path) -> tuple[bool, str]:
    if path.is_dir():
        if path.name in JUNK_DIRNAMES:
            return True, f"junk directory ({path.name})"
        return False, ""
    if path.name in JUNK_FILENAMES:
        return True, f"junk filename ({path.name})"
    if path.suffix.lower() in JUNK_EXTENSIONS:
        return True, f"junk extension ({path.suffix})"
    if path.name.endswith("~"):
        return True, "editor temp file"
    return False, ""


def collect_junk(directory: Path, recursive: bool) -> list[tuple[Path, str]]:
    found = []
    items = directory.rglob("*") if recursive else directory.iterdir()
    for item in items:
        try:
            junk, reason = is_junk(item)
            if junk:
                found.append((item, reason))
        except (OSError, PermissionError):
            pass
    return found


def item_size(path: Path) -> int:
    try:
        if path.is_file():
            return path.stat().st_size
        return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())
    except (OSError, PermissionError):
        return 0


@app.command()
def clean(
    directory: Path = typer.Argument(
        default=".",
        help="Directory to clean. Defaults to current directory.",
    ),
    recursive: bool = typer.Option(
        True, "--recursive/--no-recursive", "-r/-R",
        help="Recurse into subdirectories (default: on).",
    ),
    dry_run: bool = typer.Option(
        True, "--dry-run/--no-dry-run", "-d/-D",
        help="Preview without deleting anything (default: on).",
    ),
):
    """
    Find and remove junk files (logs, caches, temp files, etc.).
    Runs as a dry-run by default — pass --no-dry-run to delete.
    """
    directory = directory.resolve()

    if not directory.exists() or not directory.is_dir():
        console.print(f"[red]✗ Invalid directory:[/red] {directory}")
        raise typer.Exit(1)

    mode_label = (
        "[yellow]DRY RUN — nothing will be deleted[/yellow]"
        if dry_run
        else "[red]LIVE — files will be deleted[/red]"
    )

    console.print(f"\n[bold cyan]Cleaning:[/bold cyan] {directory}")
    console.print(f"[bold]Mode:[/bold] {mode_label}\n")

    junk_items = []
    with console.status("[bold green]Scanning for junk...[/bold green]"):
        junk_items = collect_junk(directory, recursive)

    if not junk_items:
        console.print("[green]✓ No junk found. Already clean![/green]")
        raise typer.Exit()

    total_size = 0
    for i, (path, reason) in enumerate(junk_items, start=1):
        size = item_size(path)
        total_size += size
        kind = "dir " if path.is_dir() else "file"
        console.print(
            f"  [cyan]{i:>3}.[/cyan] "
            f"[white]{path}[/white]  "
            f"[yellow]({reason})[/yellow]  "
            f"[dim]{kind} · {get_size_str(size)}[/dim]"
        )

    console.print(
        f"\n[bold]Found:[/bold] [yellow]{len(junk_items)} item(s)[/yellow] "
        f"— [red]{get_size_str(total_size)} reclaimable[/red]"
    )

    if dry_run:
        console.print(
            "\n[dim]Run with [bold]--no-dry-run[/bold] to delete these items.[/dim]"
        )
        raise typer.Exit()

    # --- Execute deletion ---
    deleted = 0
    failed = 0

    console.print()
    for path, reason in junk_items:
        try:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            console.print(f"[red]  deleted:[/red] {path}")
            deleted += 1
        except (OSError, PermissionError) as e:
            console.print(f"[yellow]  failed:[/yellow] {path} — {e}")
            failed += 1

    console.print(
        f"\n[bold]Done.[/bold] "
        f"Deleted: [red]{deleted}[/red]  "
        f"Failed: [yellow]{failed}[/yellow]"
    )
