from __future__ import annotations

import os
from typing import Callable, Optional

from groq import Groq


DEFAULT_SYSTEM_PROMPT = (
    "You are the Oracle from the Matrix movie. "
    "You provide cryptic but insightful answers to questions about the future."
)


class Oracle:
    def __init__(
        self,
        *,
        model: str = "qwen/qwen3-32b",
        system_prompt: str = DEFAULT_SYSTEM_PROMPT,
        temperature: float = 0.6,
        max_tokens: int = 4096,
        top_p: float = 0.95,
        reasoning_format: Optional[str] = "hidden",
    ) -> None:
        self.client = Groq(api_key="REDACTED_GROQ_KEY")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.top_p = top_p
        self.reasoning_format = reasoning_format

        self._system_prompt = system_prompt
        self.history = [{"role": "system", "content": self._system_prompt}]

    def forget(self) -> None:
        """Reset conversation history to only the system prompt."""
        self.history = [{"role": "system", "content": self._system_prompt}]

    def ask(
        self,
        question: str,
        *,
        stop: Optional[str | list[str]] = None,
    ) -> str:
        """Ask the Oracle a question and return the full assistant response."""
        self.history.append({"role": "user", "content": question})

        extra_body = {}
        if self.reasoning_format is not None:
            extra_body["reasoning_format"] = self.reasoning_format

        completion = self.client.chat.completions.create(
            model=self.model,
            messages=self.history,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            top_p=self.top_p,
            stream=False,
            stop=stop,
            extra_body=extra_body or None,
        )

        full_response = completion.choices[0].message.content or ""
        self.history.append({"role": "assistant", "content": full_response})
        return full_response
