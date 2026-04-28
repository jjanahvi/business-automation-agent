import os
from typing import Type

from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from pydantic import BaseModel


def load_api_key() -> str:
    """
    Load the Gemini API key from environment variables.

    Returns:
        The API key string.

    Raises:
        EnvironmentError: If GEMINI_API_KEY is not set.
    """
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise EnvironmentError(
            "GEMINI_API_KEY is not set. "
            "Export it or add it to your .env file."
        )
    return key


def build_llm(
    api_key: str,
    model: str = "gemini-2.5-flash",
    temperature: float = 0.1,
) -> BaseChatModel:
    """
    Instantiate a Gemini chat model using LangChain 1.x init_chat_model.

    Temperature is set low (0.1) by default for business automation —
    we want consistent, predictable structured output rather than
    creative variation.

    Args:
        api_key:     Google Gemini API key.
        model:       Model identifier. Defaults to gemini-2.5-flash.
        temperature: Sampling temperature (0.0–1.0).

    Returns:
        A configured BaseChatModel instance.
    """
    os.environ["GOOGLE_API_KEY"] = api_key
    return init_chat_model(
        model=model,
        model_provider="google_genai",
        temperature=temperature,
    )


def build_structured_llm(
    llm: BaseChatModel,
    schema: Type[BaseModel],
) -> BaseChatModel:
    """
    Bind a Pydantic schema to the LLM for structured JSON output.

    Uses LangChain's with_structured_output, which instructs the model
    to return a valid JSON object that matches the schema. The output is
    automatically parsed and validated into the Pydantic model instance.

    This is the core mechanism behind prompt chaining in this project:
    each chain step returns a typed Pydantic object, which is then
    unpacked and passed as context to the next prompt.

    Args:
        llm:    The base language model.
        schema: A Pydantic BaseModel class defining the expected output shape.

    Returns:
        A runnable that returns validated Pydantic model instances.
    """
    return llm.with_structured_output(schema)