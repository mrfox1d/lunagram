import asyncio
import logging
import os
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, BaseMiddleware, Router
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.types import Update, BotCommand
from typing import Callable, Any, Awaitable

from handlers import get_handlers_router
from db.inter import DB
from handlers.main import Cmds

# Логирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv()

token = os.getenv("TOKEN")
if not token:
    raise ValueError("❌ Добавьте TOKEN в .env файл!")

# Инициализация бота, диспетчера и БД
bot = Bot(
    token=token,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()
db = DB()
cmd = Cmds()

# ============ MIDDLEWARE ДЛЯ БД =============
class DBMiddleware(BaseMiddleware):
    """Передаёт БД в обработчики"""

    def __init__(self, db: DB):
        self.db = db

    async def __call__(
            self,
            handler: Callable[[Update, dict[str, Any]], Awaitable[Any]],
            event: Update,
            data: dict[str, Any],
    ) -> Any:
        # Передаём БД в обработчик
        data["db"] = self.db
        return await handler(event, data)


# ============ ГЛАВНАЯ ФУНКЦИЯ =============
async def main():
    """Запуск бота"""

    try:
        # ========= ИНИЦИАЛИЗАЦИЯ БД =========
        logger.info("🔌 Подключение к БД...")
        logger.info("✅ Подключено к БД")

        logger.info("📊 Инициализация таблиц...")
        await db.init()
        await cmd.init()
        logger.info("✅ Таблицы созданы")

        # ========= ПОЛУЧЕНИЕ РОУТЕРА ИЗ HANDLERS ==========
        handlers_router = get_handlers_router()

        # ========= РЕГИСТРАЦИЯ MIDDLEWARE НА ROUTER ==========
        # ВАЖНО: Middleware должен быть зарегистрирован ДО подключения к диспетчеру!
        handlers_router.message.middleware(DBMiddleware(db))
        handlers_router.callback_query.middleware(DBMiddleware(db))

        # ========= ПОДКЛЮЧЕНИЕ ROUTER К ДИСПЕТЧЕРУ =========
        dp.include_router(handlers_router)

        # ========= УСТАНОВКА КОМАНД =========
        commands = [
            BotCommand(command="start", description="Запустить бота"),
            BotCommand(command="help", description="Помощь"),
        ]
        await bot.set_my_commands(commands)
        logger.info("✅ Команды установлены")

        logger.info("🟢 Бот запущен")
        logger.info("=" * 50)

        # ========= ЗАПУСК ОПРОСА =========
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types()
        )

    except KeyboardInterrupt:
        logger.info("\n⏹️ Остановка бота...")
    except Exception as e:
        logger.error(f"❌ Ошибка: {e}", exc_info=True)
    finally:
        # ========= ЗАВЕРШЕНИЕ =========
        logger.info("🔌 Закрытие соединений...")

        logger.info("✅ БД закрыта")

        await bot.session.close()
        logger.info("✅ Сессия бота закрыта")

        logger.info("=" * 50)
        logger.info("✅ Бот остановлен")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⏹️ Прервано пользователем")