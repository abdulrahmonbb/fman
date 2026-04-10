import typer
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import box

from fman.utils import get_file_stats, iter_files

app = typer.Typer()
console = Console()


@app.command()
def scan(
	directory: Path = typer.Argument(
		default=".",
		help="Directory to scan. Defaults to current directory.",
	),
	recursive: bool = typer.Option(
		False, "--recursive", "-r", help="Recurse into subdirectories."
	),
	sort_by: str = typer.Option(
		"name", "--sort-by", "-s",
		help="Sort by: name | size | ext | modified"
	),
):
	"""
	Scan a directory and display all files in a table.
	"""
	directory = directory.resolve()

	if not directory.exists():
		console.print(f"[red]x Directory not found:[/red] {directory}")
		raise typer.Exit(1)

	if not directory.is_dir():
		console.print(f"[red]x Not a directory:[/red] {directory}")
		raise typer.Exit(1)

	console.print(f"\n[bold cyan]Scanning:[/bold cyan] {directory} \n")
	
	files = [get_file_stats(f) for f in iter_files(directory, recursive)]

	if not files:
		console.print("[yellow]No files found.[/yellow]")
		raise typer.Exit()

	# --- Sorting ---
	sort_map = {
		"name": lambda f: f["name"].lower(),
		"size": lambda f: f["size_bytes"],
		"ext": lambda f: f["extension"],
		"modified": lambda f: f["modified"],
	}

	sort_key = sort_map.get(sort_by, sort_map["name"])
	files.sort(key=sort_key)

	# --- Build the table ---
	table = Table(
		box=box.ROUNDED,
		show_header=True,
		header_style="bold magenta",
		row_styles=["", "dim"], # alternating row styles
	)

	table.add_column("#", style="cyan", width=4, justify="right")
	table.add_column("Filename", style="white", min_width=24)
	table.add_column("Extension", style="yellow", width=10)
	table.add_column("Size", style="green", width=10, justify="right")
	table.add_column("Last Modified", style="blue", width=18)

	for i, f in enumerate(files, start=1):
		table.add_row(
			str(i),
			f["name"],
			f["extension"],
			f["size_str"],
			f["modified"],
		)

		console.print(table)
		console.print(
			f"\n[bold]Total:[/bold] [green]{len(files)} file(s)[/green]"
		)

















































































