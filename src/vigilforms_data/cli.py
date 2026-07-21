from typing import Optional
import click
from vigilforms_data.generator import CaseGenerator


@click.command()
@click.option("--count", default=1, help="Number of cases to generate.")
@click.option("--seed", default=None, type=int, help="Random seed for deterministic generation.")
def main(count: int, seed: Optional[int]) -> None:
    """CLI tool to generate synthetic adverse event safety case data."""
    generator = CaseGenerator(seed=seed)
    
    cases = [generator.generate_case() for _ in range(count)]
    
    if len(cases) == 1:
        click.echo(cases[0].model_dump_json(indent=2))
    else:
        import json
        click.echo(json.dumps([c.model_dump() for c in cases], indent=2))


if __name__ == "__main__":
    main()
