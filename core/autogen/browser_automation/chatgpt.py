from pathlib import Path
from playwright.sync_api import sync_playwright

from autogen import services
from autogen.constants import ProjectState
from autogen.browser_automation import config


SITE_URL = "https://chatgpt.com"


def prepare_generate_script_prompt(theme: str) -> str:
    existing_projects = services.get_existing_projects(basename=True)
    projects_with_topic = []

    for project in existing_projects:
        state = services.read_project_state_by_name(project)

        if state["info"]["theme"] != theme or state["info"]["topic"] is None:
            continue

        projects_with_topic.append(state["info"]["topic"])
    
    return services.read_prompt(theme, "generate-script.md").replace("{{excluded-topics}}", "\n".join(projects_with_topic))


def save_script(project_name: str, script: str) -> None:
    script_path = services.get_project_dir(project_name) / "script.txt"

    services.write_file_as_text(script_path, script)


def generate_script(project_name: str) -> None:
    state = services.read_project_state_by_name(project_name)

    if state["info"]["topic"] is not None:
        return
    
    write_script_prompt = prepare_generate_script_prompt(state["info"]["theme"])

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=config.BROWSER_USER_DATA_DIR,
            executable_path=config.BROWSER_EXE_PATH,
            headless=True,
            args=[f"--profile-directory={config.BROWSER_PROFILE}"]
        )

        try:
            page = context.new_page()
            page.goto(SITE_URL)

            page.wait_for_load_state("domcontentloaded")

            temporary_chat_button = page.get_by_role(
                "button",
                name="Temporary chat"
            )

            temporary_chat_button.wait_for(
                state="visible",
                timeout=60_000
            )
            temporary_chat_button.click()

            composer = page.get_by_role("textbox").first
            composer.wait_for(state="visible", timeout=60_000)

            composer.fill(write_script_prompt)
            composer.press("Enter")

            # Wait until the final assistant response appears.
            response = page.locator(
                '[data-final-response] [data-dil-response]'
            ).last

            response.wait_for(state="visible", timeout=120_000)

            # Wait until the response text stops changing.
            previous_text = ""
            stable_checks = 0

            while stable_checks < 3:
                current_text = response.inner_text().strip()

                if current_text and current_text == previous_text:
                    stable_checks += 1
                else:
                    stable_checks = 0

                previous_text = current_text
                
                page.wait_for_timeout(1_000)

            generated_script = response.inner_text().strip()

            if not generated_script:
                raise RuntimeError("ChatGPT returned an empty response.")

            script_array = generated_script.split("\n", 1)

            if len(script_array) < 2:
                raise ValueError("Generated response does not contain a project name and script.")

            topic = script_array[0].strip()
            script = script_array[1].strip()
            project_dir = services.get_project_dir(project_name)
            state["info"]["topic"] = topic

            save_script(project_name, script)
            state["steps"].append(ProjectState.SCRIPT_GENERATION.value)
            services.write_project_state(project_dir, state)
        finally:
            context.close()

    print(f"[autogen-script-generation] Script has been generated and saved as \"core\\projects\\{project_name}\\script.txt\"")
