from faster_whisper import WhisperModel

from autogen import config
from autogen import services
from autogen.constants import ProjectState
from autogen.providers.transcript import services as transcript_services
from autogen.providers.transcript.base_provider import BaseTranscriptionProvider


MODELS_DIR = config.AUTOGEN_PLUGINS_DIR / "faster_whisper" / "models"

MODELS_DIR.mkdir(parents=True, exist_ok=True)


class FasterWhisper(BaseTranscriptionProvider):


    def __init__(self) -> None:
        self.model = WhisperModel(
            "small",
            device="cpu",
            compute_type="int8",
            download_root=str(MODELS_DIR),
        )


    def generate_transcription(self, project_name: str) -> None:
        state = services.read_project_state_by_name(project_name)
        
        if ProjectState.VOICE_OVER_GENERATION.value not in state["steps"]:
            raise RuntimeError("[autogen-transcription-generation] The project has no voice over yet")

        if ProjectState.TRANSCRIPT_GENERATION.value in state["steps"]:
            return
        
        project_dir = services.get_project_dir(project_name)
        audio_path = project_dir / "voice_over.wav"

        if not audio_path.exists():
            audio_path = project_dir / "voice_over.mp3"

        if not audio_path.exists():
            raise FileNotFoundError(f"[autogen-transcription-generation] No voice-over audio found for project \"{project_name}\"")

        segments, _ = self.model.transcribe(
            str(audio_path),
            language="en",
            beam_size=5,
            vad_filter=True,
        )

        transcript = []
        
        for segment in segments:
            start = transcript_services.format_timestamp(segment.start).replace(",", ".")
            end = transcript_services.format_timestamp(segment.end).replace(",", ".")
        
            transcript.append(f"[{start} - {end}] {segment.text.strip()}")
        
        output_path = project_dir / "transcript.txt"
        initial_transcript = "\n".join(transcript)
        corrected_transcrript = transcript_services.correct_transcript(
            state["info"]["theme"],
            state["info"]["topic"],
            services.read_file_as_text(project_dir / "script.txt"),
            initial_transcript
        )
        
        output_path.write_text(corrected_transcrript, encoding="utf-8")
        state["steps"].append(ProjectState.TRANSCRIPT_GENERATION.value)
        services.write_project_state(project_dir, state)
        print(f"[autogen-transcription-generation] Transcription has been generated and saved as \"core\\project\\{project_name}\\{output_path.name}\".")

