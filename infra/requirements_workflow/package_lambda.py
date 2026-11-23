"""Build the Linux x86_64 Lambda artifact without modifying the dashboard resources."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Path for the Lambda .zip")
    destination = parser.parse_args().destination.resolve()
    if destination.suffix != ".zip":
        parser.error("Destination must end in .zip")
    destination.parent.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parent
    with TemporaryDirectory() as directory:
        stage = Path(directory)
        subprocess.run([
            sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--no-compile",
            "--only-binary=:all:", "--python-version", "3.12",
            "--platform", "manylinux2014_x86_64",
            "--platform", "manylinux_2_28_x86_64",
            "--platform", "manylinux_2_34_x86_64",
            "--target", str(stage), "-r", str(source / "requirements.txt"),
        ], check=True)
        code = stage / "requirements_workflow"
        code.mkdir()
        for name in ("__init__.py", "models.py", "pipeline.py", "handler.py"):
            shutil.copyfile(source / name, code / name)
        shutil.make_archive(str(destination.with_suffix("")), "zip", root_dir=stage)


if __name__ == "__main__":
    main()
