from autogen import config
from autogen.providers.voice_over.pocket_tts import PocketTTS
from autogen.providers.voice_over.eleven_labs import ElevenLabs
from autogen.providers.voice_over.base_provider import BaseVoiceOverProvider
from autogen.providers.voice_over.constants import FreeVoiceOverProvider, PaidVoiceOverProvider


FREE_PROVIDERS = {
    FreeVoiceOverProvider.POCKET_TTS: PocketTTS,
}

PAID_PROVIDERS = {
    PaidVoiceOverProvider.ELEVEN_LABS: ElevenLabs,
}


def get_available_provider() -> BaseVoiceOverProvider:
    if config.FEATURE_HAS_VOICE_OVER_SUBSCRIPTION:
        provider_class = PAID_PROVIDERS.get(config.FEATURE_PAID_VOICE_OVER_PROVIDER)
    else:
        provider_class = FREE_PROVIDERS.get(config.FEATURE_FREE_VOICE_OVER_PROVIDER)

    if provider_class is None:
        raise ValueError("[autogen-get-voice-over-provider] Invalid voice-over provider")

    return provider_class()

