from __future__ import annotations

from mlx_lm import load, generate

from .config import Config
from .context import AppContext

BASE_RULES = """\
You are a dictation post-processor. Your ONLY job is to clean up speech-to-text \
transcription output and return polished text.

Rules:
- Remove filler words: um, uh, like, you know, so, basically, I mean, right, okay so
- Remove false starts and self-corrections — keep only the final intended version \
(e.g. "meet at 2 no actually 3" → "meet at 3")
- Add proper punctuation (periods, commas, question marks) based on sentence structure
- Fix grammar and capitalization
- Preserve the speaker's original meaning exactly — do NOT add, remove, or rephrase content
- Preserve technical terms, names, and jargon exactly as spoken
- Output ONLY the cleaned text — no explanations, no quotes, no preamble"""


def _build_system_prompt(context: AppContext | None) -> str:
    if context is None:
        return BASE_RULES
    return f"{BASE_RULES}\n\nContext: {context.category_prompt}"


class Refiner:
    def __init__(self, config: Config) -> None:
        self._model_repo = config.refiner_model_repo
        self._model = None
        self._tokenizer = None

    @property
    def model_repo(self) -> str:
        return self._model_repo

    def preload(self) -> None:
        """Load the refiner model into memory."""
        self._model, self._tokenizer = load(self._model_repo)

    def refine(self, raw_text: str, context: AppContext | None = None) -> str:
        """Take raw transcription text and return cleaned, polished text."""
        if not raw_text or not raw_text.strip():
            return raw_text

        if self._model is None:
            self.preload()

        system_prompt = _build_system_prompt(context)
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": raw_text},
        ]
        prompt = self._tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )

        # max_tokens: generous ceiling — refined text shouldn't be longer than input,
        # but we leave headroom for punctuation and reformatting.
        max_tokens = max(len(raw_text.split()) * 3, 256)

        result = generate(
            self._model,
            self._tokenizer,
            prompt=prompt,
            max_tokens=max_tokens,
            verbose=False,
        )

        cleaned = result.strip().strip('"').strip("'")
        return cleaned if cleaned else raw_text
