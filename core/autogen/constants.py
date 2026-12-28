from enum import Enum


class ProjectState(Enum):
    PROJECT_CREATION = "project-creation"
    SCRIPT_GENERATION = "script-generation"
    VOICE_OVER_GENERATION = "voice-over-generation"
    TRANSCRIPT_GENERATION = "transcript-generation"

