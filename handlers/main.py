import aiosqlite

from aiogram import Router, F, Bot
from aiogram.types import BusinessConnection, Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.filters import Command, CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

import os
from db.inter import DB

db = DB()
router = Router()

from aiogram.types import InputMediaPhoto  # Добавь этот импорт в начало файла!

@router.message(CommandStart())
@router.callback_query(F.data == "menu")
async def command_start(event: Message | CallbackQuery, state: FSMContext):
    await state.clear()
    is_callback = isinstance(event, CallbackQuery)
    message = event.message if is_callback else event
    user_id = event.from_user.id
    first_name = event.from_user.first_name

    user = await db.get_user(user_id)
    kb = InlineKeyboardBuilder()
    path = "utils/lunabanner.jpg"

    if user:
        text = f"С возвращением в <b>lunaGram</b>, <b>{first_name}</b>.\n\n"
    else:
        await db.create_user(user_id)
        text = f"Добро пожаловать в <b>lunaGram</b>, <b>{first_name}</b>.\n\n"

    kb.add(InlineKeyboardButton(text="Как использовать?", callback_data="interaction",
                                icon_custom_emoji_id="5873121512445187130"))
    kb.add(InlineKeyboardButton(text="Команды", callback_data="commands", icon_custom_emoji_id="5931546553868095844"))
    kb.add(InlineKeyboardButton(text="Поддержать разработку", callback_data="donate",
                                icon_custom_emoji_id="6028530359975548369"))
    kb.adjust(2, 1)

    caption_text = (
        f"{text}"
        f"🌙 <b>lunaGram</b> — инновационный клиент, "
        f"позволяющий просматривать исходный текст удалённых и изменённых сообщений, "
        f"использовать такие функции Telegram Business, как автоматическое приветствие, автоответчик с помощью DeepSeek, "
        f"без установки сторонних форков Telegram и покупки Premium.\n\n"
        f"Выберите действие ниже:"
    )

    # Логика отправки/редактирования
    if not os.path.exists(path):
        if is_callback:
            await message.edit_text(text=caption_text, reply_markup=kb.as_markup())
        else:
            await message.answer(text=caption_text, reply_markup=kb.as_markup())
    else:
        if is_callback:
            # Если бот до этого показывал другое фото, мы его заменяем.
            # Если до этого фото НЕ БЫЛО, Telegram выдаст ошибку, но у тебя в `cb_interaction` фото есть, так что всё ок.
            await message.edit_media(
                media=InputMediaPhoto(media=FSInputFile(path), caption=caption_text),
                reply_markup=kb.as_markup()
            )
        else:
            await message.answer_photo(photo=FSInputFile(path), caption=caption_text, reply_markup=kb.as_markup())

    if is_callback:
        await event.answer()  # Гасим часики на кнопке

@router.callback_query(F.data == "interaction")
async def cb_interaction(cb: CallbackQuery, bot: Bot, state: FSMContext):
    await state.clear()
    path = "utils/lunainteraction.jpg"

    kb = InlineKeyboardBuilder().add(InlineKeyboardButton(text="В меню", callback_data="menu", icon_custom_emoji_id="5877629862306385808"))

    bot = await bot.get_me()
    username = bot.username


    if not os.path.exists(path):
        await cb.message.edit_text(text=f"<tg-emoji emoji-id='5886440807325504167'>📰</tg-emoji> "
                                        f"<b>Инструкция по началу использования lunaGram</b>.\n\n"
                                        f"<b>№1</b>\n<blockquote>Перейдите в <b>Настройки</b> → <b>Telegram для бизнеса</b> → <b>Чат-боты</b>.</blockquote>\n"
                                        f"<b>№2</b>.\n<blockquote>В поле «<b>Ссылка или @имя бота</b>» укажите username нашего бота: @{username}.</blockquote>\n"
                                        f"<b>№3</b>.\n<blockquote>Выдайте разрешения:\n"
                                        f"・<b>Чаты, доступные боту</b>: <b>Все личные чаты, кроме...</b> (можете настроить исключения)\n"
                                        f"・<b>Сообщения</b>: <b>Чтение сообщение</b>, <b>Ответы на сообщения</b>, <b>Удаление исходящих</b> & <b>входящих</b>\n"
                                        f"・<b>Профиль</b>: <b>Изменение имени</b></blockquote>\n\n"
                                        f"Бот будет готов к работе. "
                                        f"По умолчанию из функций включены только просмотр удаленных сообщений и история изменений сообщений. "
                                        f"Другие функции, например, время в никнейме в формате [ЧЧ:ММ], вы можете включить с помощью команд, доступных <a href='https://telegra.ph/lunaGram--spisok-komand-05-18'>тут</a>",
                                reply_markup=kb.as_markup())

    else:
        await cb.message.edit_media(media=InputMediaPhoto(media=FSInputFile(path), caption=f"<tg-emoji emoji-id='5886440807325504167'>📰</tg-emoji> "
                                                                                           f"<b>Инструкция по началу использования lunaGram</b>.\n\n"
                                                                                           f"<b>№1</b>\n<blockquote>Перейдите в <b>Настройки</b> → <b>Telegram для бизнеса</b> → <b>Чат-боты</b>.</blockquote>\n"
                                                                                           f"<b>№2</b>.\n<blockquote>В поле «<b>Ссылка или @имя бота</b>» укажите username нашего бота: @{username}.</blockquote>\n"
                                                                                           f"<b>№3</b>.\n<blockquote>Выдайте разрешения:\n"
                                                                                           f"・<b>Чаты, доступные боту</b>: <b>Все личные чаты, кроме...</b> (можете настроить исключения)\n"
                                                                                           f"・<b>Сообщения</b>: <b>Чтение сообщение</b>, <b>Ответы на сообщения</b>, <b>Удаление исходящих</b> & <b>входящих</b>\n"
                                                                                           f"・<b>Профиль</b>: <b>Изменение имени</b></blockquote>\n\n"
                                                                                           f"Бот будет готов к работе. "
                                                                                           f"По умолчанию из функций включены только просмотр удаленных сообщений и история изменений сообщений. "
                                                                                           f"Другие функции, например, время в никнейме в формате [ЧЧ:ММ], вы можете включить с помощью команд, доступных по кнопке в меню бота."),
                                      reply_markup=kb.as_markup())

    await cb.answer()

class Cmds:
    def __init__(self):
        self.path = "db/cmds.db"

    async def init(self):
        async with aiosqlite.connect(self.path) as db:
            await db.execute("CREATE TABLE IF NOT EXISTS commands (name TEXT PRIMARY KEY, description TEXT)")
            await db.commit()

    async def add_command(self, name: str, description: str = "Описание к команде пока не добавлено."):
        async with aiosqlite.connect(self.path) as db:
            await db.execute("INSERT OR IGNORE INTO commands (name, description) VALUES (?, ?)", (name, description))
            await db.commit()

    async def edit_cmd_description(self, name: str, description: str):
        async with aiosqlite.connect(self.path) as db:
            await db.execute("UPDATE commands SET description = ? WHERE name = ?", (description, name))
            await db.execute()

    async def get_cmd_list(self):
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute("SELECT name, description FROM commands ORDER BY name ASC")
            return cur.fetchall()

cmd = Cmds()


@router.callback_query(F.data == "commands")
async def cb_commands(cb: CallbackQuery):
    path = "utils/lunacommands.jpg"  # Путь к баннеру команд (если есть)

    # Кнопка возврата в меню
    kb = InlineKeyboardBuilder().add(
        InlineKeyboardButton(text="В меню", callback_data="menu", icon_custom_emoji_id="5877629862306385808")
    )

    # Получаем команды из БД
    commands_list = await cmd.get_cmd_list()

    if not commands_list:
        text_commands = "<i>Список команд пока пуст...</i>"
    else:
        # Формируем красивый список с разным форматированием
        text_commands = "<b>📜 Доступные команды lunaGram:</b>\n\n"
        for name, description in commands_list:
            text_commands += f"🔹 <code>/{name}</code> — <i>{description}</i>\n"

    # Проверка на наличие баннера и отправка
    if not os.path.exists(path):
        await cb.message.edit_text(
            text=text_commands,
            reply_markup=kb.as_markup()
        )
    else:
        await cb.message.edit_media(
            media=InputMediaPhoto(media=FSInputFile(path), caption=text_commands),
            reply_markup=kb.as_markup()
        )

    await cb.answer()

class Value(StatesGroup):
    value = State()

@router.callback_query(F.data == "donate")
async def cb_donate(cb: CallbackQuery, state: FSMContext):
    path = "utils/lunadonate.jpg"

    kb = InlineKeyboardBuilder()

    text_commands = ("</b><tg-emoji emoji-id='6028530359975548369'>💎</tg-emoji> Поддержка проекта</b>\n\n"
                     "Наш проект распространяется полностью бесплатно, и, "
                     "если вы хотите поддержать старания разработчиков, "
                     "вы можете отправить любую сумму <tg-emoji emoji-id='5956561749070057536'>⭐️</tg-emoji> Stars.\n\n"
                     "Введите сумму доната:")

    if not os.path.exists(path):
        await cb.message.edit_text(
            text=text_commands,
            reply_markup=kb.as_markup()
        )
    else:
        await cb.message.edit_media(
            media=InputMediaPhoto(media=FSInputFile(path), caption=text_commands),
            reply_markup=kb.as_markup()
        )

    await cb.answer()