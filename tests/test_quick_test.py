from pathlib import Path

from quick_test import run_phase1_cli


def test_run_phase1_cli_uses_absolute_main_path(monkeypatch):
    captured = {}

    def fake_run(cmd, check):
        captured["cmd"] = cmd
        captured["check"] = check

        class Completed:
            returncode = 0

        return Completed()

    monkeypatch.setattr("quick_test.subprocess.run", fake_run)

    workbook = Path("data/sample_input/phase1_sample.xlsx")
    code = run_phase1_cli(workbook)

    assert code == 0
    assert captured["check"] is False
    assert captured["cmd"][0]
    assert captured["cmd"][1].endswith("main.py")
    assert Path(captured["cmd"][1]).is_absolute()
    assert captured["cmd"][2] == str(workbook)
