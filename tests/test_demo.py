import runpy
import tempfile


def test_demo_prints_expected_settlement(tmp_path, monkeypatch, capsys):
    original_named_temporary_file = tempfile.NamedTemporaryFile

    def create_temporary_file(**kwargs):
        return original_named_temporary_file(dir=tmp_path, **kwargs)

    monkeypatch.setattr(tempfile, "NamedTemporaryFile", create_temporary_file)
    runpy.run_module("app.demo", run_name="__main__")

    output = capsys.readouterr().out
    assert "Dev pays Asha ₹34.00" in output
    assert "Rhea pays Asha ₹33.00" in output
