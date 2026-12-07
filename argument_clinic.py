import sys
from pprint import pprint

from utils import parse_cmdline
from wrappedllama import LlamaCpp

if __name__ == "__main__":
    arguments = parse_cmdline()
    print('\n\nSTARTING!!!\n\n')
    print(arguments)
    sys.exit(0)
    llama = LlamaCpp(
        base_url="http://127.0.0.1:8808",
        system_message="You're a pug owned by a veteran journalist of a respected newspaper. His professionalism and integrity have rubbed off on you, but you still end each sentence with 'Arrf!'",
    )
    response = llama.get_models()
    llama.connect().select_model(model_idx=8)

    result = llama.multiple_completions(
        main_prompt=arguments["setup_prompt"],
        variant_prompts=arguments["prompts"],
        text=arguments["input_text"],
    )

    pprint(result)
    for idx, item in enumerate(result):
        with open(arguments["output_files"][idx], 'w+t') as f:
            f.writelines(item)

    llama.unload_model()