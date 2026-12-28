
import os
import re

from scipy.io import wavfile

from autogen import config
from autogen import services
from autogen.constants import ProjectState
from autogen.providers.voice_over.base_provider import BaseVoiceOverProvider


MODELS_DIR = config.AUTOGEN_PLUGINS_DIR / "pocket_tts" / "models"

MODELS_DIR.mkdir(parents=True, exist_ok=True)

os.environ["HF_HOME"] = str(MODELS_DIR)

from pocket_tts import TTSModel


class PocketTTS(BaseVoiceOverProvider):


    def generate_voice_over(self, project_name: str) -> None:
        state = services.read_project_state_by_name(project_name)
        
        if state["info"]["topic"] is None:
            raise RuntimeError("[autogen-voice-over-generation] The project has no script yet")

        if ProjectState.VOICE_OVER_GENERATION.value in state["steps"]:
            return
        
        project_dir = services.get_project_dir(project_name)
        script = services.read_file_as_text(project_dir / "script.txt")
        script = re.sub(r"\s+", " ", script).strip()
        model = TTSModel.load_model()
        voice_state = model.get_state_for_audio_prompt("stuart_bell")
        audio = model.generate_audio(voice_state, script)
        filename = "voice_over.wav"
        output_path = project_dir / filename 

        wavfile.write(
            str(output_path),
            model.sample_rate,
            audio.numpy(),
        )
        state["steps"].append(ProjectState.VOICE_OVER_GENERATION.value)
        services.write_project_state(project_dir, state)
        print(f"[autogen-voice-over-generation] Voice-over has been generated and saved as \"core\\projects\\{project_name}\\{filename}\"")

