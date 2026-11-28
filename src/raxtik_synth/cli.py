import json
from pathlib import Path

import click

from raxtik_synth.generators import CaseGenerator


@click.command()
@click.option(
    "-n",
    "--count",
    default=1,
    type=int,
    show_default=True,
    help="Number of cases to generate.",
)
@click.option(
    "-s",
    "--seed",
    default=None,
    type=int,
    help="Random seed for deterministic generation.",
)
@click.option(
    "-o",
    "--output",
    type=click.Path(dir_okay=False, writable=True),
    help="Output file path (supports .json or .jsonl). If omitted, prints to stdout.",
)
def main(count: int, seed: int | None, output: str | None) -> None:
    """CLI tool to generate synthetic adverse event safety case data."""
    if count <= 0:
        raise click.BadParameter(
            "Count must be a positive integer greater than 0.",
            param_hint=["--count", "-n"],
        )

    generator = CaseGenerator(seed=seed)
    cases = [generator.generate_case() for _ in range(count)]

    if output:
        out_path = Path(output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.suffix.lower() == ".jsonl":
            with open(out_path, "w", encoding="utf-8") as f:
                for c in cases:
                    f.write(c.model_dump_json() + "\n")
        else:
            with open(out_path, "w", encoding="utf-8") as f:
                if len(cases) == 1:
                    f.write(cases[0].model_dump_json(indent=2) + "\n")
                else:
                    json.dump([c.model_dump(mode="json") for c in cases], f, indent=2)
                    f.write("\n")
        click.echo(f"Successfully generated {count} case(s) to {output}")
    else:
        if len(cases) == 1:
            click.echo(cases[0].model_dump_json(indent=2))
        else:
            click.echo(json.dumps([c.model_dump(mode="json") for c in cases], indent=2))


if __name__ == "__main__":
    main()
