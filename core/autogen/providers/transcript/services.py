from playwright.sync_api import sync_playwright

from autogen import config
from autogen import services
from autogen.providers import config as providers_config
from autogen.providers.transcript.constants import TranscriptionProvider
from autogen.providers.transcript.faster_whisper import FasterWhisper
from autogen.providers.transcript.base_provider import BaseTranscriptionProvider


PROVIDERS = {
    TranscriptionProvider.FASTER_WHISPER: FasterWhisper,
}


def format_timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)

    hours = milliseconds // 3_600_000
    milliseconds %= 3_600_000

    minutes = milliseconds // 60_000
    milliseconds %= 60_000

    secs = milliseconds // 1000
    milliseconds %= 1000

    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"


def prepare_correct_transcript_prompt(theme: str, topic: str, script: str, initial_transcript: str) -> str:
    return (
        services.read_prompt(theme, "correct-transcript.md")
            .replace("{{topic}}", topic)
            .replace("{{initial-transcript}}", initial_transcript)
            .replace("{{script}}", script)
    )


def correct_transcript(theme: str, topic: str, script: str, initial_transcript: str) -> str:
    correct_transcript_prompt = prepare_correct_transcript_prompt(theme, topic, script, initial_transcript)
    
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=providers_config.BROWSER_USER_DATA_DIR,
            executable_path=providers_config.BROWSER_EXE_PATH,
            headless=False,
            args=[f"--profile-directory={providers_config.BROWSER_PROFILE}"]
        )

        try:
            page = context.new_page()
            
            page.goto("https://chatgpt.com")
            page.wait_for_load_state("domcontentloaded")

            temporary_chat_button = page.get_by_role("button", name="Temporary chat")

            temporary_chat_button.wait_for(
                state="visible",
                timeout=60_000
            )
            temporary_chat_button.click()

            composer = page.get_by_role("textbox").first
            
            composer.wait_for(state="visible", timeout=60_000)
            composer.fill(correct_transcript_prompt)
            composer.press("Enter")

            # Wait until the final assistant response appears.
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

            correction = response.inner_text().strip()

            if not correction:
                raise RuntimeError("ChatGPT returned an empty response.")

            if len(correction) < 2:
                raise ValueError("[autogen-transcript-correction] Generated response does not contain a transcript correction.")

            return correction
        finally:
            context.close()


def get_available_provider() -> BaseTranscriptionProvider:
    provider_class = PROVIDERS.get(config.FEATURE_TRANSCRIPTION_PROVIDER)

    if provider_class is None:
        raise ValueError("[autogen-get-transcription-provider] Invalid transcription provider")

    return provider_class()

