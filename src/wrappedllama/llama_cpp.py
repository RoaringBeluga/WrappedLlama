from collections.abc import Iterable
from json import JSONDecodeError

import httpx2
from openai import OpenAI
from openai.types.chat import ChatCompletion

from wrappedllama import LlamaCppNoModelException, LlamaCppNotConnectedException

MODELS_ENDPOINT = lambda base: f"{base}/models"
COMPLETION_ENDPOINT = lambda base: f"{base}/chat/completions"
PROPS_ENDPOINT = lambda base: f"{base}/props"
MODEL_UNLOAD_ENDPOINT = lambda base: f"{base}/models/unload"


class LlamaCpp:
    """llama.cpp - local model"""

    def __init__(self, base_url: str, system_message: str | None = None):
        self._base_url: str = base_url
        self._router: bool = False
        self._active_model: str | None = None
        self._models: list[str] = []
        self._system_message: str = (
            system_message
            if system_message is not None
            else "You are a curmudgeon pig farmer experienced in Kotlin programming"
        )
        self._client: OpenAI | None = None

    def connect(self):
        self._client = OpenAI(api_key="NONE", base_url=self._base_url)
        return self

    def is_router(self) -> bool:
        r = httpx2.get(PROPS_ENDPOINT(self._base_url))
        data = r.json()
        return data.get("role", None) is not None

    def select_model(self, model_id: str | None = None, model_idx: int = 0):
        if (model_idx > len(self._models) + 1) and model_id not in self._models:
            raise ValueError(
                f"Model {' index ' + str(model_idx) if model_id is None else ' id ' + model_id} not found. Known models: {self._models}"
            )
        if model_id is not None:
            self._active_model = model_id
        else:
            self._active_model = self._models[model_idx]
        return self

    def get_models(self) -> list[str]:
        r = httpx2.get(MODELS_ENDPOINT(self._base_url))
        result: list[str] = []
        try:
            r.raise_for_status()
            data = r.json().get("data")
        except httpx2.HTTPStatusError as exc:
            print(
                f"Error response {exc.response.status_code} while requesting {exc.request.url!r}."
            )
            raise
        except JSONDecodeError as err:
            print(
                f"Error response {err} while trying to parse data from response. Actual response: {r.text!r}."
            )
            raise
        except ValueError as err:
            print(
                f"Error response {err} - not the llama.cpp in router mode. Actual response: {r.text!r}."
            )
            raise
        for item in data:
            if item["object"] == "model":
                model_id = item["id"]
                self._models.append(model_id)
                result.append(model_id)
        if self.is_router():
            self._router = True
            self._active_model = self._models[0]
        return result

    def unload_model(self, model_id: str | None = None) -> bool:
        result = False
        if model_id is not None:
            payload = {"model": model_id}
        else:
            payload = {"model": self._active_model}
        r = httpx2.post(MODEL_UNLOAD_ENDPOINT(self._base_url), json=payload)
        try:
            r.raise_for_status()
            result = r.json().get("success", False)
        except httpx2.HTTPStatusError as exc:
            print(
                f"Error response {exc.response.status_code} while requesting {exc.request.url!r}."
            )

        return result

    def completion(
        self, messages: list[str] | Iterable[str] = tuple("What model are you?")
    ) -> None | str | list[str]:
        if self._client is None:
            raise LlamaCppNotConnectedException("Client connection was not initiated!")
        if self._active_model is None:
            raise LlamaCppNoModelException("Model is not selected!")
        message_data = [{"role": "user", "content": item} for item in messages]
        result: ChatCompletion = self._client.chat.completions.create(
            model=self._active_model,
            messages=message_data,
        )
        if len(result.choices) == 0:
            return_result = None
        elif len(result.choices) == 1:
            return_result = result.choices[0].message.content
        else:
            return_result = []
            for item in result.choices:
                return_result.append(item.message.content)  # .model_dump_json(indent=2)
        return return_result

    def multiple_completions(
        self, main_prompt: str | Iterable[str], variant_prompts: Iterable[str], text: Iterable[str]|str|None
    ) -> Iterable[str]:
        if self._client is None:
            raise LlamaCppNotConnectedException("Client connection was not initiated!")
        if self._active_model is None:
            raise LlamaCppNoModelException("Model is not selected!")
        starting_prompt = (
            {"role": "user", "content": main_prompt}
            if isinstance(main_prompt, str)
            else {"role": "user", "content": " ".join(main_prompt)}
        )
        final_text = (
            '\n'.join(text)
            if isinstance(main_prompt, str)
            else text
        )
        return_result = []
        for prompt in variant_prompts:
            result: ChatCompletion = self._client.chat.completions.create(
                model=self._active_model,
                messages=[starting_prompt, {"role": "user", "content": f'{prompt}\n{final_text}'}],
            )
            if len(result.choices) == 0:
                return_result = None
            elif len(result.choices) == 1:
                return_result.append([result.choices[0].message.content])
            else:
                for item in result.choices:
                    return_result.append(
                        [item.message.content]
                    )  # .model_dump_json(indent=2)
        return return_result
