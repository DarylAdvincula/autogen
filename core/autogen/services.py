import json

from uuid import uuid4
from pathlib import Path

from autogen import config
from autogen.constants import ProjectState


def get_project_dir(project_name: str) -> Path:
    return config.AUTOGEN_PROJECTS_DIR / project_name


def get_existing_projects(basename: bool = False) -> list[Path | str]:
    return [project_dir.name if basename else project_dir for project_dir in config.AUTOGEN_PROJECTS_DIR.iterdir() if not str(project_dir).endswith(".gitkeep")]


def get_existing_themes(basename: bool = False) -> list[Path | str]:
    return [theme_dir.name if basename else theme_dir for theme_dir in config.AUTOGEN_THEMES_DIR.iterdir()]

    
def write_file_as_text(file_path: Path, content: str) -> None:
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(content)


def read_file_as_text(file_path: Path) -> str:
    with open(file_path) as file:
        return file.read()


def read_file_as_dict(file_path: Path) -> dict:
    with open(file_path) as file:
        return json.load(file)


def read_prompt(theme: str, prompt: str) -> str:
    prompt_path = config.AUTOGEN_THEMES_DIR / theme / "prompts" / prompt
    return read_file_as_text(prompt_path)


def write_project_state(project_dir: Path, new_state: dict) -> None:
    with open(project_dir / "state.json", "w") as project_state_file:
        json.dump(new_state, project_state_file, indent=4)


def read_project_state_by_dir(project_dir: Path) -> dict:
    return read_file_as_dict(project_dir / "state.json")


def read_project_state_by_name(project_name: str) -> dict:
    return read_file_as_dict(config.AUTOGEN_PROJECTS_DIR / project_name / "state.json")


def create_project(theme: str) -> Path:
    if theme not in get_existing_themes(basename=True):
        raise ValueError("[autogen-project-setup] Invalid theme")
    
    project_name = str(uuid4()).replace("-", "")[:8]
    project_dir = config.AUTOGEN_PROJECTS_DIR / project_name

    project_dir.mkdir(parents=True, exist_ok=True)
    print(f"[autogen-project-creation] Project has been created as \"{project_name}\" with theme \"{theme}\".")
    write_project_state(project_dir, {
        "info": {
            "name": project_name,
            "theme": theme,
            "topic": None
        },
        "steps": [
            ProjectState.PROJECT_CREATION.value
        ]
    })
    return project_dir


def generate_transcription(project_name: str) -> None:
    pass