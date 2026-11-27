"""Запуск бота с обходом битого DNS и автоперезапуском при сетевых сбоях."""
import asyncio
import logging
import time

import netfix  # noqa: F401  (обязательно до импорта aiogram)
import bot as bot_module

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("run")

MAX_ATTEMPTS = 50
DELAY_SECONDS = 10


if __name__ == "__main__":
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            asyncio.run(bot_module.main())
            break
        except (KeyboardInterrupt, SystemExit):
            logger.info("Bot stopped")
            break
        except Exception as exc:  # сетевые и прочие сбои — перезапуск
            logger.warning("attempt %s/%s failed: %s: %s", attempt, MAX_ATTEMPTS, type(exc).__name__, exc)
            time.sleep(DELAY_SECONDS)
    else:
        logger.error("giving up after %s attempts", MAX_ATTEMPTS)
