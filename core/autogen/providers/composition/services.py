
from autogen import config
from autogen import services
from autogen.providers.composition.chat_gpt import ChatGPT
from autogen.providers.composition.constants import CompositionProvider
from autogen.providers.composition.base_provider import BaseCompositionProvider


PROVIDERS = {
    CompositionProvider.CHAT_GPT: ChatGPT,
}


def prepare_generate_composition_prompt(theme: str, transcript: str, target_duration: float) -> str:
    return (
        services.read_prompt(theme, "generate-composition.md")
            .replace("{{transcript}}", transcript)
            .replace("{{target-duration}}", str(target_duration))
    )


def save_composition(project_name: str, composition: str) -> None:
    composition_path = services.get_project_dir(project_name) / "composition" / "index.html"

    services.write_file_as_text(composition_path, composition)


def get_available_provider() -> BaseCompositionProvider:
    provider_class = PROVIDERS.get(config.FEATURE_COMPOSITION_PROVIDER)

    if provider_class is None:
        raise ValueError("[autogen-get-composition-provider] Invalid composition provider")

    return provider_class()

