import hashlib
import typer
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box

app = typer.Typer()
console = Console()


def hash_file(path: Path, chunk_size: int = 8192) -> str:
	"""Compute MD5 hash of a file's contents."""
	hasher = hashlib.md5()
	with open(path, "rb") as f:
		while chunk := f.read(chunk_size):
			hasher.update(chunk)
	return hasher.hexdigest()


def find_duplicates(directory: Path, recursive: bool) -> dict[str, list[Path]]:
	"""
	Walk the directory, hash every file, and return a dict where keys are hashes and values are lists of paths sharing that hash.
	Only entries with 2+ files are duplicates.
	"""
	hash_map: dict[str, list[Path]] = {}

	if recursive:
		all_files = directory.rglob("*")
	else:
		all_files = directory.iterdir()

	for item in all_files:
		if not item.is_file():
			continue
		try:
			file_hash = hash_file(item)
			hash_map.setdefault(file_hash, []).append(item)
		except (OSError, PermissionError) as e:
			console.print(f"[yellow] skipped (unreadable):[/yellow] {item.name} -- {e}")
	return {h: paths for h, paths in hash_map.items() if len(paths) > 1}



@app.command()
def dupes(
	directory: Path = typer.Argument(
		default=".",
		help="Directory to scan for duplicates.",
	),
	recursive: bool = typer.Option(
		False, "--recursive", "-r",
		help="Recurse into subdirectories.",
	),
	delete: bool = typer.Option(
		False, "--delete", "-d",
		help="Interactively delete duplicates (keeps the first found).",
	),
):

	"""
	Find duplicate files by content hash.
	Use --delete to interactively remove duplicates.
	"""
	directory = directory.resolve()

	if not directory.exists() or not directory.is_dir():
		console.print(f"[red]x Invalid directory:[/red] {directory}")
		raise typer.Exit(1)

	console.print(f"\n[bold cyan]Scanning for duplicates:[/bold cyan] {directory}\n")
	
	with console.status("[bold green]Hashing files...[/bold green]"):
		duplicates = find_duplicates(directory, recursive)

	if not duplicates:
		console.print("[green]✓ No duplicates found.[/green]")
		raise typer.Exit()

	# --- Count totals ---
	total_groups = len(duplicates)
	total_wasted = 0

	for group_num, (file_hash, paths) in enumerate(duplicates.items(), start=1):
		# Wasted space = size of all copies except the first
		file_size = paths[0].stat().st_size
		wasted = file_size * (len(paths) - 1)
		total_wasted += wasted

		table = Table(
			title=f"[bold]Group {group_num}[/bold] - len {len(paths)} identical files",
			box=box.ROUNDED,
			header_style="bold magenta",
			show_header=True,
		)
		table.add_column("#", style="cyan", width=4, justify="right")
		table.add_column("file Path", style="white", min_width=36)
		table.add_column("Size", style="green", width=10, justify="right")
		table.add_column("Hash (MD5)", style="dim", width=34)

		from fman.utils import get_size_str
		for i, path in enumerate(paths):
			label = "[green](keep)[/green]" if i == 0 else "[red](dupe)[/red]"
			table.add_row(
				str(i),
				f"{path} {label}",
				get_size_str(path.stat().st_size),
				file_hash,
			)

		console.print(table)

		# --- Interactive delete ---
		if delete:
			for path in paths[1]: # skip the first (keeper)
				confirm = typer.confirm(
					f"\n Delete {path.name}?", default=False
				)
				if confirm:
					path.unlink()
					console.print(f"	[red]deleted:[/red] {path}")
				else:
					console.print(f"	[dim]kept:[/dim] {path.name}")

		console.print()

	from fman.utils import get_size_str
	console.print(
		f"[bold]Summary:[/bold] "
		f"[yellow]{total_groups} duplicate group(s)[/yellow] - "
		f"[red]{get_size_str(total_wasted)} wasted[/red]"
	)

	if not delete:
		console.print(
			"[dim]Run with [bold]--delete[/bold] to interactively remove duplicates.[/dim]"
		)
