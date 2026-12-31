import os
import json

from ollama import Client


RESPONSE_SCHEMA = {
    "type": "object",    
    "properties": {
        "answerable": {
            "type": "boolean"
        },
        "answer": {
            "type": "string"
        },
        "citations": {
            "type": "array",
            "items": {
                "type": "integer"
            }
        }
    },
    "required": [
        "answerable",
        "answer",
        "citations"
    ],
    "additionalProperties": False
}


class LLMClient:

    def __init__(
        self,
        model_name: str = "qwen3:4b"
    ):
        # Lưu tên mô hình vào đối tượng
        self.model_name = model_name
        # Khởi tạo Ollama Client
        self.client = Client(
            host=os.getenv(
                "RAG_OLLAMA_URL",
                "http://localhost:11434"
            ),
            timeout=180.0
        )

    def generate(
        self,
        messages: list[dict]
    ) -> dict:

        response = self.client.chat(
            model=self.model_name,
            messages=messages,
            stream=False,
            think= False,
            format=RESPONSE_SCHEMA,
            # if think = true:
                #options={
                    # "temperature": 0.6,
                    #  "num_ctx": 8192,
                    #  "num_predict": 2048
                # }
            options={
                "temperature": 0.0,
                "num_ctx": 4096,
                "num_predict": 512
            }
        )

        content = response.message.content
        result = json.loads(content)

        if not isinstance(result, dict):
            raise ValueError("Invalid LLM response")

        return result
