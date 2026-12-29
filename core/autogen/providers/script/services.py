
from autogen import config
from autogen import services
from autogen.providers.script.chat_gpt import ChatGPT
from autogen.providers.script.base_provider import BaseScriptProvider
from autogen.providers.script.constants import FreeScriptProvider, PaidScriptProvider


FREE_PROVIDERS = {
    FreeScriptProvider.CHAT_GPT: ChatGPT,
}

PAID_PROVIDERS = {
    
}


def prepare_generate_script_prompt(theme: str) -> str:
    existing_projects = services.get_existing_projects(basename=True)
    projects_with_topic = []

    for project in existing_projects:
        state = services.read_project_state_by_name(str(project))

        if state["info"]["theme"] != theme or state["info"]["topic"] is None:
            continue

        projects_with_topic.append(state["info"]["topic"])
    
    return services.read_prompt(theme, "generate-script.md").replace("{{excluded-topics}}", "\n".join(projects_with_topic))


def save_script(project_name: str, script: str) -> None:
    script_path = services.get_project_dir(project_name) / "script.txt"

    services.write_file_as_text(script_path, script)


def get_available_provider() -> BaseScriptProvider:
    if config.FEATURE_HAS_VOICE_OVER_SUBSCRIPTION:
        provider_class = PAID_PROVIDERS.get(config.FEATURE_PAID_SCRIPT_PROVIDER)
    else:
        provider_class = FREE_PROVIDERS.get(config.FEATURE_FREE_SCRIPT_PROVIDER)

    if provider_class is None:
        raise ValueError("[autogen-get-script-provider] Invalid script provider")

    return provider_class()

