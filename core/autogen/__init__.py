import sys

from autogen import services
from autogen.providers.script import services as script_services
from autogen.providers.voice_over import services as voice_over_services
from autogen.providers.composition import services as composition_services
from autogen.providers.transcript import services as transcription_services


def run_theme_list_display() -> None:
    for theme in services.get_existing_themes(basename=True):
        print(theme)


def run_project_list_display() -> None:
    for project in services.get_existing_projects(basename=True):
        print(project)


def run_pipeline(project_name: str) -> None:
    script_services.get_available_provider().generate_script(project_name)
    voice_over_services.get_available_provider().generate_voice_over(project_name)
    transcription_services.get_available_provider().generate_transcription(project_name)
    services.initalize_composition(project_name)
    composition_services.get_available_provider().generate_composition(project_name)


def main():
    args = sys.argv
    no_value_keys = ["new", "oneshot", "resume", "list-projects", "list-themes"]
    kwargs = {}

    for arg in args:
        if "=" in arg:
            key, value = arg.split("=")
            kwargs[key] = value
            continue

        if arg in no_value_keys:
            kwargs[arg] = True
            continue

    if "list-themes" in kwargs:
        run_theme_list_display()
        return

    if "list-projects" in kwargs:
        run_project_list_display()
        return

    if "new" in kwargs and "theme" in kwargs:
        project_path = services.create_project(kwargs["theme"])

        if "oneshot" in kwargs:
            run_pipeline(project_path.name)

        return
    
    if "resume" in kwargs and "project" in kwargs:
        run_pipeline(kwargs["project"])
        return
