from dataclasses import dataclass, field
from os import PathLike


@dataclass
class Config:
    main_prompt: str
    main_prompt_file: PathLike | None = None
    prompts: list[str] | None = None
    prompt_files: list[PathLike] | None = None
    input_texts: list[str] = field(default_factory=list)
    input_files: list[PathLike] | None = None
    output_files: list[PathLike] | None = None
    repetitions: int = 1

    def load(self):
        if self.main_prompt_file is not None:
            with open(self.main_prompt_file, "rt") as f:
                tmp = f.readlines()
                self.main_prompt = (
                    f"{self.main_prompt}\n{'\n'.join([line.strip() for line in tmp])}"
                )
        if self.prompt_files is not None:
            if self.prompts is None:
                self.prompts = []
            for item in self.prompt_files:
                with open(item, "rt") as f:
                    tmp = f.read()
                    self.prompts.append(tmp)
        if self.input_files is not None:
            for item in self.input_files:
                with open(item, "rt") as f:
                    tmp = f.read()
                    self.input_texts.append(tmp)
