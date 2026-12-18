"""Запуск двух примеров с сохранением TOML."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def demo():
    """Показать оба результата и записать их в output."""
    folder = ROOT / "output"
    folder.mkdir(exist_ok=True)
    for name in ("audio", "garden"):
        source = ROOT / "examples" / f"{name}.conf"
        command = [sys.executable, "-m", "src", "-i", str(source)]
        result = subprocess.check_output(command, cwd=ROOT, text=True)
        target = folder / f"{name}.toml"
        target.write_text(result, encoding="utf-8")
        print(f"output/{target.name}\n{result}")


if __name__ == "__main__":
    demo()
