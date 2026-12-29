from playwright.sync_api import sync_playwright

from autogen import services
from autogen.providers import config
from autogen.constants import ProjectState
from autogen.providers.composition import services as composition_services
from autogen.providers.composition.base_provider import BaseCompositionProvider


class ChatGPT(BaseCompositionProvider):


    def generate_composition(self, project_name: str) -> None:
        state = services.read_project_state_by_name(project_name)

        if ProjectState.COMPOSITION_INITIALIZATION.value not in state["steps"]:
            raise RuntimeError("[autogen-composition-generation] The project's composition was not initialized yet")

        if ProjectState.COMPOSITION_GENERATION.value in state["steps"]:
            return

        project_dir = services.get_project_dir(project_name)
        composition_dir = project_dir / "composition"
        target_duration = services.get_project_voice_over_duration(project_name)
        transcript = services.read_file_as_text(project_dir / "transcript.txt")
        generate_composition_prompt = composition_services.prepare_generate_composition_prompt(
            state["info"]["theme"],
            transcript,
            target_duration,
        )

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=config.BROWSER_USER_DATA_DIR,
                executable_path=config.BROWSER_EXE_PATH,
                headless=False,
                args=[f"--profile-directory={config.BROWSER_PROFILE}"],
            )

            try:
                page = context.new_page()
                page.goto("https://chatgpt.com")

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
    
                composer.fill(generate_composition_prompt)
                composer.press("Enter")

                response = page.locator('[data-final-response] [data-dil-response]').last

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
    
                generated_composition = response.inner_text()

                if not generated_composition:
                    raise RuntimeError("[autogen-generate-composition] ChatGPT returned an empty response.")

                # Save the generated composition.
                composition_file = composition_dir / "index.html"
                
                composition_file.write_text(generated_composition, encoding="utf-8",)
                state["steps"].append(ProjectState.COMPOSITION_GENERATION.value)
                services.write_project_state(project_dir, state)

            finally:
                context.close()

        print(f"[autogen-composition-generation] Composition generated and saved as \"core\\projects\\{project_name}{composition_file.name}\"")

