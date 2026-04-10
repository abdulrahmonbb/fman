import shutil
import typer
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box

app = typer.Typer()
console = Console()

# --- File type mapping ---
EXTENSION_MAP = {
    "Images":     [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "Videos":     [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "Audio":      [".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a", ".wma"],
    "Documents":  [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".md", ".csv"],
    "Archives":   [".zip", ".tar", ".gz", ".bz2", ".rar", ".7z", ".xz"],
    "Code":       [".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".sh", ".env"],
    "Fonts":      [".ttf", ".otf", ".woff", ".woff2"],
    "Executables":[".exe", ".deb", ".rpm", ".AppImage", ".bin", ".dmg"],
}

def get_category(extension: str) -> str:
    """Return the category folder name for a given file extension."""
    ext = extension.lower()
    for category, extensions in EXTENSION_MAP.items():
        if ext in extensions:
            return category
    return "Misc"


@app.command()
def organize(
    directory: Path = typer.Argument(
        default=".",
        help="Directory to organize. Defaults to current directory.",
    ),
    dry_run: bool = typer.Option(
        True, "--dry-run/--no-dry-run", "-d/-D",
        help="Preview changes without moving anything (default: on).",
    ),
):
    """
    Organize files into subfolders by type (Images, Documents, etc.).
    Runs as a dry-run by default — pass --no-dry-run to apply changes.
    """
    directory = directory.resolve()

    if not directory.exists() or not directory.is_dir():
        console.print(f"[red]✗ Invalid directory:[/red] {directory}")
        raise typer.Exit(1)

    # Collect only files directly in the directory (not subfolders)
    files = [f for f in directory.iterdir() if f.is_file()]

    if not files:
        console.print("[yellow]No files found to organize.[/yellow]")
        raise typer.Exit()

    # --- Build preview table ---
    table = Table(
        box=box.ROUNDED,
        header_style="bold magenta",
        show_header=True,
        row_styles=["", "dim"],
    )
    table.add_column("Filename", style="white", min_width=28)
    table.add_column("Extension", style="yellow", width=12)
    table.add_column("→ Destination", style="cyan", min_width=16)

    plan = []  # list of (src, dest) tuples

    for f in sorted(files, key=lambda x: x.name.lower()):
        category = get_category(f.suffix)
        dest_folder = directory / category
        dest_path = dest_folder / f.name

        table.add_row(f.name, f.suffix.lower() or "(none)", category)
        plan.append((f, dest_path, dest_folder))

    mode_label = "[yellow]DRY RUN — no files will be moved[/yellow]" if dry_run else "[green]LIVE — files will be moved[/green]"
    console.print(f"\n[bold cyan]Organizing:[/bold cyan] {directory}")
    console.print(f"[bold]Mode:[/bold] {mode_label}\n")
    console.print(table)

    if dry_run:
        console.print(
            "\n[dim]Run with [bold]--no-dry-run[/bold] to apply these changes.[/dim]"
        )
        raise typer.Exit()

    # --- Execute the moves ---
    moved = 0
    skipped = 0

    for src, dest_path, dest_folder in plan:
        dest_folder.mkdir(exist_ok=True)

        if dest_path.exists():
            console.print(f"[yellow]  skipped (exists):[/yellow] {src.name}")
            skipped += 1
            continue

        shutil.move(str(src), str(dest_path))
        console.print(f"[green]  moved:[/green] {src.name} → {dest_folder.name}/")
        moved += 1

    console.print(f"\n[bold]Done.[/bold] Moved: [green]{moved}[/green]  Skipped: [yellow]{skipped}[/yellow]")
