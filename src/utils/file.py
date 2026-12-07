from os import PathLike
from pathlib import Path


def text_from_file(file_path: PathLike | Path | str) -> str:
    with open(file_path, "rt") as f:
        text = f.readlines()
    return " ".join(text)


def text_to_file(file_path: PathLike | Path | str, buffer: str | list[str]):
    with open(file_path, "wt") as f:
        f.writelines(buffer)
