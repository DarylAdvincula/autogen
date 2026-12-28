import re

from pathlib import Path
from playwright.sync_api import sync_playwright

from autogen import services
from autogen.providers import config
from autogen.constants import ProjectState
from autogen.providers.voice_over.base_provider import BaseVoiceOverProvider


class ElevenLabs(BaseVoiceOverProvider):

    
    def generate_voice_over(self, project_name: str) -> None:
        state = services.read_project_state_by_name(project_name)
    
        if state["info"]["topic"] is None:
            raise RuntimeError("[autogen-voice-over-generation] The project has no script yet")

        if ProjectState.VOICE_OVER_GENERATION.value in state["steps"]:
            return
    
        project_dir = services.get_project_dir(project_name)
        script = services.read_file_as_text(project_dir / "script.txt")
        script = re.sub(r"\s+", " ", script).strip()
    
        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=config.BROWSER_USER_DATA_DIR,
                executable_path=config.BROWSER_EXE_PATH,
                headless=False,
                args=[f"--profile-directory={config.BROWSER_PROFILE}"]
            )
    
            try:
                page = context.new_page()
    
                page.goto("https://elevenlabs.io/app/speech-synthesis/text-to-speech")
                page.wait_for_load_state("domcontentloaded")
    
                editor = page.locator('[contenteditable="true"].ProseMirror')
                
                editor.wait_for(state="visible", timeout=60_000)
                editor.fill(script)
    
                generate_button = page.locator('[data-testid="tts-generate"]')
                
                generate_button.wait_for(state="visible", timeout=60_000)
                generate_button.click()
    
                download_button = page.get_by_role("button", name="Download").first
                
                download_button.wait_for(state="visible", timeout=180_000)
                
                with page.expect_download(timeout=60_000) as download_info:
                    download_button.click()
    
                download = download_info.value
                extension = Path(download.suggested_filename).suffix
                filename = "voice_over" + extension
                
                download.save_as(project_dir / filename)
                state["steps"].append(ProjectState.VOICE_OVER_GENERATION.value)
                services.write_project_state(project_dir, state)
                print(f"[autogen-voice-over-generation] Voice-over has been generated and saved as \"core\\projects\\{project_name}\\{filename}\"")
            finally:
                context.close()
