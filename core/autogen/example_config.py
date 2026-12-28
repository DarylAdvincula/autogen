from pathlib import Path

from autogen.providers.script.constants import FreeScriptProvider, PaidScriptProvider
from autogen.providers.voice_over.constants import FreeVoiceOverProvider, PaidVoiceOverProvider


AUTOGEN_DIR = Path(__file__).resolve().parent

AUTOGEN_THEMES_DIR = AUTOGEN_DIR / "themes"

AUTOGEN_PLUGINS_DIR = AUTOGEN_DIR.parent / "plugins"

AUTOGEN_PROJECTS_DIR = AUTOGEN_DIR.parent / "projects"

FEATURE_HAS_SCRIPT_SUBSCRIPTION = False

FEATURE_FREE_SCRIPT_PROVIDER = FreeScriptProvider.CHAT_GPT

FEATURE_PAID_SCRIPT_PROVIDER = None

FEATURE_HAS_VOICE_OVER_SUBSCRIPTION = False

FEATURE_FREE_VOICE_OVER_PROVIDER = FreeVoiceOverProvider.POCKET_TTS

FEATURE_PAID_VOICE_OVER_PROVIDER = PaidVoiceOverProvider.ELEVEN_LABS

