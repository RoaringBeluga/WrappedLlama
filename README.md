| Method       | Endpoint	                   | Purpose                                                                                                                            |
|--------------|----------------------------|------------------------------------------------------------------------------------------------------------------------------------|
| GET          | `/health`                  | Liveness check: 200 when ready, 503 while loading                                                                                  |
| POST         | `/completion`	              | Native completion with the full llama.cpp option set (token arrays, n_probs logprobs, id_slot pinning, per-request LoRA scales, …) |                                                   |
| POST         | `/tokenize`, `/detokenize` | 	Convert between text and tokens                                                                                                    |                                                   |
| POST         | `/apply-template`          | 	Apply the model’s chat template without running inference                                                                          |                                                   |
| POST         | `/infill`                  | 	Fill-in-the-middle code completion from input_prefix and input_suffix                                                              |                                                   |
| GET          | `/props`                   | 	Server and model properties (context size, chat template, modalities)                                                              |                                                   |
| GET          | `/slots`                   | 	Current state of each processing slot                                                                                              |                                                   |
| GET          | `/metrics`                 | 	Prometheus metrics (requires --metrics)                                                                                            |                                                   |
| GET<br/>POST | `/lora-adapters`           | List and set LoRA adapter scales at runtime                                                                                        |                                                   |

## Options

| Option                            | Usage|                                                                        
|-----------------------------------|------------------------------------------------------------------------------|
| `--prompt \| -P <prompt>`         | Prompt to use for the run                                                    |
| `--prompt-file \| -F <filename>`  | Filename to read the prompt from                                             |
| `--input-text \| -T <input text>` | Input text                                                                   |
| `--input-file \| -F <filename>`   | File(s) containing input text                                                |
| `--output-file \| -O <filename>`  | Output file(s)                                                               |
| `--repeat \| -r <n>`              | Repeat **n** times. Output file names, if provided, will be *n_\<filename\>* |

