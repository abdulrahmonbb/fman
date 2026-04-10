import typer
from rich.console import Console
from rich import print as rprint

from fman.commands.scan import scan
from fman.commands.organize import organize
from fman.commands.dupes import dupes
from fman.commands.clean import clean
from fman.commands.stats import stats

app = typer.Typer(
    name="fman",
    help="📦 fman — your terminal file manager. Scan, organize, dedupe, and clean.",
    add_completion=False,
)

console = Console()

def version_callback(value: bool):
    if value:
        rprint("[bold cyan]fman[/bold cyan] version [green]0.1.0[/green]")
        raise typer.Exit()

@app.callback()
def main(
    version: bool = typer.Option(
        None,
        "--version",
        "-v",
        help="Show version and exit.",
        callback=version_callback,
        is_eager=True,
    )
):
    """fman — file manager for the terminal."""
    pass

app.command("scan")(scan)
app.command("organize")(organize)
app.command("dupes")(dupes)
app.command("clean")(clean)
app.command("stats")(stats)

if __name__ == "__main__":
    app()
