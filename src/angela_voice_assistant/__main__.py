import atexit
import importlib
import os

from angela_voice_assistant.answers import PRE_MADE_ANSWERS
from angela_voice_assistant.config import config
from angela_voice_assistant.handlers.base import base_router
from angela_voice_assistant.handlers.local_music import local_music_router
from angela_voice_assistant.handlers.timer import timer_router
from angela_voice_assistant.handlers.weather import weather_router
from angela_voice_assistant.handlers.wiki import wiki_router
from angela_voice_assistant.handlers.open_program import op_pr_router
from angela_voice_assistant.instances import assistant, dispatcher


def main() -> None:
    if not os.path.exists(config.CACHE_DIR):
        os.mkdir(config.CACHE_DIR)

    assistant.set_answers(PRE_MADE_ANSWERS)

    if config.AVATAR_ENABLED and assistant.tts.avatar_client is None:
        avatar_module = importlib.import_module("angela_voice_assistant.2D_avatar.client")
        avatar_client = avatar_module.AvatarClient(
            browser=config.AVATAR_BROWSER,
            width=config.AVATAR_WINDOW_WIDTH,
            height=config.AVATAR_WINDOW_HEIGHT,
            x=config.AVATAR_WINDOW_X,
            y=config.AVATAR_WINDOW_Y,
            borderless=config.AVATAR_WINDOW_BORDERLESS,
            always_on_top=config.AVATAR_ALWAYS_ON_TOP,
            track_mouse=config.AVATAR_MOUSE_TRACKING,
            avatar_only=True,
            model_path=config.AVATAR_MODEL_PATH or None,
        )
        assistant.tts.set_avatar_client(avatar_client)
        atexit.register(avatar_client.close)

    assistant.include_routers(
        base_router,
        local_music_router,
        timer_router,
        weather_router,
        wiki_router,
        op_pr_router,
    )

    dispatcher.run()


if __name__ == "__main__":
    main()
