import argparse
import os
from os import PathLike

from pathlib import Path
from pprint import pprint

def existing_file(path_arg: Path|str|PathLike):
    try:
        path = Path(path_arg)
        if path.exists():
            return path
        else:
            raise FileNotFoundError(f'File not found: {path}')
    except TypeError as err:
        raise TypeError(f'Missing option or wrong option type: {path_arg}') from err

def parse_cmdline():
    main_parser = argparse.ArgumentParser()
    subparsers = main_parser.add_subparsers(title='Commands', dest='subparser_name', help="valid commands")
    main_parser.add_argument("--verbose", "-v", help="Verbose", action='store_true')



    parser_redo = subparsers.add_parser('redo')
    parser_redo.add_argument("-M", "--main-prompt", type=str, default=None, help="Prompt to use for the run")
    parser_redo.add_argument("--main-prompt-file", "-m", type=existing_file, default=None, help="Prompt to use for the run")
    parser_redo.add_argument("--prompt", "-P", type=str, default=None, action='extend', nargs='+', help="Prompt to use for the run",)
    parser_redo.add_argument("--prompt-file", "-F", type=existing_file, action='extend', nargs='+', help="Filename to read the prompt from")
    parser_redo.add_argument("--input-text", "-t", type=str, action='extend', nargs='+', help="Input text", )
    parser_redo.add_argument("--input-file", "-I", type=existing_file, action='extend', nargs='+', help="Filename(s) to read the input text from",)
    parser_redo.add_argument( "--output-file", "-O", type=str, action='extend', nargs='+', default=None, help="Output file(s)")
    parser_redo.add_argument("additional_prompts", type=str, nargs=argparse.REMAINDER)
    parser_redo.set_defaults(handler=parse_arguments)

    parser_model = subparsers.add_parser('model')
    parser_model.add_argument('--list', '-l', action='store_true', help='List available models')
    parser_model.add_argument('--unload', '-u', action='store_true', help='Unload active model')
    parser_model.add_argument("data", type=str, nargs=argparse.REMAINDER)
    parser_model.set_defaults(handler=parse_models)

    args = main_parser.parse_args()
    return args.handler(args)

def do_nothing(args):

    return {'command': args.command,}

def parse_models(args):
    return {"command": args.command, "data": args.data}

def parse_arguments(args):
    final_main_prompt: str = f'{args.main_prompt}' + os.linesep if args.main_prompt is not None else ''
    if args.main_prompt_file is not None:
        with open(args.main_prompt_file, "rt") as f:
            tmp: str = f.read()
            if args.verbose:
                print("Main prompt read from file: ", args.main_prompt_file)
                pprint(tmp)
            final_main_prompt = final_main_prompt + tmp
    if args.verbose:
        print("Main prompt: ", final_main_prompt)

    final_prompts = args.prompt if args.prompt is not None else []
    final_prompts.extend(args.additional_prompts if args.additional_prompts is not None else [])
    if args.prompt_file is not None:
        for item in args.prompt_file:
            with open(item, "rt") as f:
                tmp = f.read()
                final_prompts.append(tmp)

    input_texts = args.input_text if args.input_text is not None else []
    if args.input_file is not None:
        for item in args.input_file:
            with open(item, "rt") as f:
                tmp = f.read()
                input_texts.append(tmp)
    final_input_text = '\n'.join(input_texts)

    output_file_list = args.output_file

    config = {
        "command": args.command,
        "setup_prompt": final_main_prompt,
        "prompts": final_prompts,
        "input_text": final_input_text,
        "output_files": output_file_list,
    }

    if args.verbose:
        print("Arguments passed:")
        pprint(args)
        print("Resulting config:")
        pprint(config)

    return config
