import json
from pathlib import Path

from click.testing import CliRunner

from raxtik_synth.cli import main


def test_cli_default() -> None:
    runner = CliRunner()
    result = runner.invoke(main, [])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert "case_id" in data
    assert "patient" in data


def test_cli_seed_reproducibility() -> None:
    runner = CliRunner()
    result1 = runner.invoke(main, ["--seed", "42"])
    result2 = runner.invoke(main, ["--seed", "42"])
    assert result1.exit_code == 0
    assert result2.exit_code == 0
    assert result1.output == result2.output


def test_cli_count_multiple() -> None:
    runner = CliRunner()
    result = runner.invoke(main, ["--count", "3", "--seed", "123"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert isinstance(data, list)
    assert len(data) == 3


def test_cli_invalid_count() -> None:
    runner = CliRunner()
    result = runner.invoke(main, ["--count", "0"])
    assert result.exit_code != 0
    assert "positive integer greater than 0" in result.output

    result_neg = runner.invoke(main, ["--count", "-5"])
    assert result_neg.exit_code != 0


def test_cli_output_json(tmp_path: Path) -> None:
    runner = CliRunner()
    out_file = tmp_path / "cases.json"
    result = runner.invoke(main, ["--count", "2", "-o", str(out_file), "--seed", "99"])
    assert result.exit_code == 0
    assert out_file.exists()

    with open(out_file, encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) == 2


def test_cli_output_jsonl(tmp_path: Path) -> None:
    runner = CliRunner()
    out_file = tmp_path / "cases.jsonl"
    result = runner.invoke(main, ["--count", "3", "-o", str(out_file), "--seed", "99"])
    assert result.exit_code == 0
    assert out_file.exists()

    lines = [
        line.strip()
        for line in out_file.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(lines) == 3
    for line in lines:
        data = json.loads(line)
        assert "case_id" in data
