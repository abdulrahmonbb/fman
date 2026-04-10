import typer
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich import box
from collections import defaultdict

from fman.utils import get_file_stats, iter_files, get_size_str

app = typer.Typer()
console = Console()


@app.command()
def stats(
	directory: Path = typer.Argument(
		default=".",
		help="Directory to anlyse. Defaults to current directory.",
	),
	recursive: bool = typer.Option(
		True, "--recursive/--no-recursive", "-r/-R",
		help="Recurse into subdirectories (default: on).",
	),
	top: int = typer.Option(
		5, "--top", "-t",
		help="Number of largest files to show.",
	),
):
	"""
	Show a summary of a directory: size breakdown, file types, and largest files.
	"""
	directory = directory.resolve()

	if not directory.exists() or not directory.is_dir():
		console.print(f"[red]x Invalid directory:[/red] {directory}")
		raise typer.Exit(1)
	
	console.print(f"\n[bold cyan]Stats for:[/bold cyan] {directory}\n")

	with console.status("[bold green]Analysing files...[/bold green]"):
		files = [get_file_stats(f) for f in iter_files(directory, recursive)]

	if not files:
		console.print("[yellow]No files found.[/yellow]")
		raise typer.Exit()

	# --- Aggregate stats ---
	total_size = sum(f["size_bytes"] for f in files)
	total_files = len(files)

	# Group by extension
	ext_groups: dict = defaultdict(lambda: {"count": 0, "size": 0})
	for f in files:
		ext = f["extension"]
		ext_groups[ext]["count"] += 1
		ext_groups[ext]["size"] += f["size_bytes"]

	# Sort extensions by total size
	sorted_exts = sorted(
		ext_groups.items(),
		key=lambda x: x[1]["size"],
		reverse=True
	)

	# Top N largest files
	largest = sorted(files, key=lambda f: f["size_bytes"], reverse=True)[:top]

	# Newest and oldest
	newest = max(files, key=lambda f: f["modified"])
	oldest = min(files, key=lambda f: f["modified"])

	# --- Summary panel ---
	summary_lines = [
		f"[bold]Total files:[/bold]		[green]{total_files}[/green]",
		f"[bold]Total size:[/bold]		[green]{get_size_str(total_size)}[/green]",
		f"[bold]Total types:[/bold]		[green]{len(ext_groups)}[/green]",
		f"[bold]Newest file:[/bold]		[cyan]{newest['name']}[/cyan] [dim]({newest['modified']})[/dim]"
		f"[bold]Oldest file:[/bold]		[cyan]{oldest['name']}[/cyan] [dim]({oldest['modified']})[/dim]"
	]

	console.print(Panel(
		"\n".join(summary_lines),
		title="[bold magenta]Summary[/bold magenta]",
		border_style="magenta",
		expand=False,
	))

	console.print()

	# --- File types breakdown table ---
	type_table = Table(
		title="[bold]File Types[/bold]",
		box=box.SIMPLE_HEAD,
		header_style="bold magenta",
		show_header=True,
		min_width=44,
	)
	type_table.add_column("Extension", style="yellow", width=12)
	type_table.add_column("Count", style="cyan", width=8, justify="right")
	type_table.add_column("Total Size", style="green", width=12, justify="right")
	type_table.add_column("% of Dir", style="blue", width=10, justify="right")

	for ext, data in sorted_exts[:15]: # top 15 types
		pct = (data["size"] / total_size * 100) if total_size else 0
		type_table.add_row(
			ext,
			str(data["count"]),
			get_size_str(data["size"]),
			f"{pct:.1f}%",
		)

	# --- Largest files table ---
	large_table = Table(
		title=f"[bold]Top {top} Largest Files[/bold]",
		box=box.SIMPLE_HEAD,
		header_style="bold magenta",
		show_header=True,
		min_width=44
	)
	large_table.add_column("Filename", style="white", min_width=24)
	large_table.add_column("Size", style="green", width=10, justify="right")
	large_table.add_column("Modified", style="blue", width=18)

	for f in largest:
		large_table.add_row(
			f["name"],
			f["size_str"],
			f["modified"],
		)

	console.print(Columns([type_table, large_table], equal=False, expand=False))
	console.print()
