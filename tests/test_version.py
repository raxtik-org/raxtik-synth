import raxtik_synth


def test_version() -> None:
    assert hasattr(raxtik_synth, "__version__")
    assert isinstance(raxtik_synth.__version__, str)
    assert raxtik_synth.__version__ != ""
