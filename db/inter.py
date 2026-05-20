import aiosqlite
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any


class DB:
    def __init__(self):
        self.path = "db/data.db"

    # ===== INITIALIZATION =====
    async def init(self):
        """Инициализация таблиц"""
        async with aiosqlite.connect(self.path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users
                (
                    id INTEGER PRIMARY KEY,
                    welcome_message_text TEXT,
                    time_in_name INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'none'
                )
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS conversations
                (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    business_connection_id TEXT NOT NULL,
                    chat_id INTEGER NOT NULL UNIQUE,
                    user_id INTEGER,
                    username TEXT,
                    full_name TEXT,
                    gpt_enabled INTEGER DEFAULT 0,
                    system_prompt TEXT,
                    is_blocked INTEGER DEFAULT 0,
                    created_at TEXT,
                    updated_at TEXT,
                    last_message_at TEXT
                )
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS messages
                (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL,
                    message_id INTEGER NOT NULL,
                    sender_id INTEGER NOT NULL,
                    sender_role TEXT NOT NULL,
                    text TEXT,
                    caption TEXT,
                    content_type TEXT NOT NULL,
                    file_id TEXT,
                    is_deleted INTEGER DEFAULT 0,
                    created_at TEXT,
                    FOREIGN KEY (conversation_id) REFERENCES conversations (id)
                )
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS message_edits
                (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL,
                    message_id INTEGER NOT NULL,
                    old_text TEXT,
                    old_caption TEXT,
                    edited_at TEXT,
                    FOREIGN KEY (chat_id) REFERENCES conversations (chat_id)
                )
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS media
                (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_id INTEGER NOT NULL,
                    file_id TEXT NOT NULL,
                    media_type TEXT NOT NULL,
                    saved_at TEXT,
                    FOREIGN KEY (message_id) REFERENCES messages (id)
                )
            """)

            await db.commit()

    # ===== BASE OPERATIONS =====
    async def execute(self, query: str, params: tuple = ()) -> None:
        """Выполнить запрос без возврата результатов"""
        async with aiosqlite.connect(self.path) as db:
            await db.execute(query, params)
            await db.commit()

    async def fetchone(self, query: str, params: tuple = ()) -> Optional[aiosqlite.Row]:
        """Получить один результат"""
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(query, params)
            return await cursor.fetchone()

    async def fetchall(self, query: str, params: tuple = ()) -> List[aiosqlite.Row]:
        """Получить все результаты"""
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(query, params)
            return await cursor.fetchall()

    # ===== USERS =====
    async def create_user(self, user_id: int) -> None:
        """Создать нового пользователя"""
        await self.execute(
            "INSERT INTO users (id) VALUES (?)",
            (user_id,)
        )

    async def get_user(self, user_id: int) -> Optional[aiosqlite.Row]:
        """Получить пользователя по ID"""
        return await self.fetchone(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        )

    async def update_user_status(self, user_id: int, status: str) -> None:
        """Обновить статус пользователя"""
        await self.execute(
            "UPDATE users SET status = ? WHERE id = ?",
            (status, user_id)
        )

    async def set_welcome_message(self, user_id: int, text: str) -> None:
        """Установить приветственное сообщение"""
        await self.execute(
            "UPDATE users SET welcome_message_text = ? WHERE id = ?",
            (text, user_id)
        )

    async def toggle_time_in_name(self, user_id: int, enabled: bool) -> None:
        """Включить/отключить время в имени"""
        await self.execute(
            "UPDATE users SET time_in_name = ? WHERE id = ?",
            (int(enabled), user_id)
        )

    # ===== CONVERSATIONS =====
    async def create_conversation(
            self,
            business_connection_id: str,
            chat_id: int,
            user_id: int,
            username: Optional[str],
            full_name: str
    ) -> None:
        """Создать новую беседу"""
        now = datetime.now().isoformat()
        await self.execute(
            """INSERT INTO conversations
               (business_connection_id, chat_id, user_id, username, full_name, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (business_connection_id, chat_id, user_id, username, full_name, now, now)
        )

    async def get_conversation(self, chat_id: int) -> Optional[aiosqlite.Row]:
        """Получить беседу по chat_id"""
        return await self.fetchone(
            "SELECT * FROM conversations WHERE chat_id = ?",
            (chat_id,)
        )

    async def get_conversation_by_id(self, conversation_id: int) -> Optional[aiosqlite.Row]:
        """Получить беседу по ID"""
        return await self.fetchone(
            "SELECT * FROM conversations WHERE id = ?",
            (conversation_id,)
        )

    async def conversation_exists(self, chat_id: int) -> bool:
        """Проверить существование беседы"""
        result = await self.fetchone(
            "SELECT id FROM conversations WHERE chat_id = ?",
            (chat_id,)
        )
        return result is not None

    async def update_last_message_time(self, chat_id: int) -> None:
        """Обновить время последнего сообщения"""
        now = datetime.now().isoformat()
        await self.execute(
            "UPDATE conversations SET last_message_at = ?, updated_at = ? WHERE chat_id = ?",
            (now, now, chat_id)
        )

    async def set_gpt_enabled(self, chat_id: int, enabled: bool) -> None:
        """Включить/отключить GPT в беседе"""
        await self.execute(
            "UPDATE conversations SET gpt_enabled = ? WHERE chat_id = ?",
            (int(enabled), chat_id)
        )

    async def set_system_prompt(self, chat_id: int, prompt: str) -> None:
        """Установить системный промпт"""
        await self.execute(
            "UPDATE conversations SET system_prompt = ? WHERE chat_id = ?",
            (prompt, chat_id)
        )

    async def set_conversation_blocked(self, chat_id: int, blocked: bool) -> None:
        """Заблокировать/разблокировать беседу"""
        await self.execute(
            "UPDATE conversations SET is_blocked = ? WHERE chat_id = ?",
            (int(blocked), chat_id)
        )

    async def delete_conversation(self, chat_id: int) -> None:
        """Удалить беседу"""
        conv = await self.get_conversation(chat_id)
        if conv:
            await self.execute(
                "DELETE FROM messages WHERE conversation_id = ?",
                (conv['id'],)
            )
            await self.execute(
                "DELETE FROM message_edits WHERE chat_id = ?",
                (chat_id,)
            )
            await self.execute(
                "DELETE FROM conversations WHERE chat_id = ?",
                (chat_id,)
            )

    async def get_all_conversations(self, owner_id: int) -> List[aiosqlite.Row]:
        """Получить все беседы пользователя"""
        return await self.fetchall(
            "SELECT * FROM conversations WHERE user_id = ? ORDER BY updated_at DESC",
            (owner_id,)
        )

    async def get_gpt_conversations(self, owner_id: int) -> List[aiosqlite.Row]:
        """Получить все беседы с включённым GPT"""
        return await self.fetchall(
            "SELECT * FROM conversations WHERE user_id = ? AND gpt_enabled = 1 ORDER BY updated_at DESC",
            (owner_id,)
        )

    # ===== MESSAGES =====
    async def create_message(
            self,
            conversation_id: int,
            message_id: int,
            sender_id: int,
            sender_role: str,
            text: Optional[str],
            caption: Optional[str],
            content_type: str,
            file_id: Optional[str] = None
    ) -> None:
        """Создать сообщение"""
        now = datetime.now().isoformat()
        await self.execute(
            """INSERT INTO messages
               (conversation_id, message_id, sender_id, sender_role, text, caption, content_type, file_id, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (conversation_id, message_id, sender_id, sender_role, text, caption, content_type, file_id, now)
        )
        conv = await self.get_conversation_by_id(conversation_id)
        if conv:
            await self.update_last_message_time(conv['chat_id'])

    async def get_message(self, chat_id: int, message_id: int) -> Optional[aiosqlite.Row]:
        """Получить сообщение по ID"""
        return await self.fetchone(
            """SELECT m.*
               FROM messages m
               JOIN conversations c ON m.conversation_id = c.id
               WHERE c.chat_id = ? AND m.message_id = ? AND m.is_deleted = 0""",
            (chat_id, message_id)
        )

    async def get_messages(self, conversation_id: int) -> List[aiosqlite.Row]:
        """Получить все сообщения из беседы"""
        return await self.fetchall(
            "SELECT * FROM messages WHERE conversation_id = ? AND is_deleted = 0 ORDER BY created_at ASC",
            (conversation_id,)
        )

    async def get_last_messages(self, conversation_id: int, limit: int = 20) -> List[aiosqlite.Row]:
        """Получить последние N сообщений"""
        return await self.fetchall(
            """SELECT * FROM messages
               WHERE conversation_id = ? AND is_deleted = 0
               ORDER BY created_at DESC LIMIT ?""",
            (conversation_id, limit)
        )

    async def mark_message_deleted(self, chat_id: int, message_id: int) -> None:
        """Отметить сообщение как удалённое"""
        await self.execute(
            """UPDATE messages SET is_deleted = 1
               WHERE message_id = ? AND conversation_id IN
               (SELECT id FROM conversations WHERE chat_id = ?)""",
            (message_id, chat_id)
        )

    async def update_message(
            self,
            chat_id: int,
            message_id: int,
            text: Optional[str] = None,
            caption: Optional[str] = None
    ) -> None:
        """Обновить текст или подпись сообщения"""
        if text is not None:
            await self.execute(
                """UPDATE messages SET text = ?
                   WHERE message_id = ? AND conversation_id IN
                   (SELECT id FROM conversations WHERE chat_id = ?)""",
                (text, message_id, chat_id)
            )
        if caption is not None:
            await self.execute(
                """UPDATE messages SET caption = ?
                   WHERE message_id = ? AND conversation_id IN
                   (SELECT id FROM conversations WHERE chat_id = ?)""",
                (caption, message_id, chat_id)
            )

    async def message_exists(self, chat_id: int, message_id: int) -> bool:
        """Проверить существование сообщения"""
        result = await self.fetchone(
            """SELECT id FROM messages
               WHERE message_id = ? AND conversation_id IN
               (SELECT id FROM conversations WHERE chat_id = ?)""",
            (message_id, chat_id)
        )
        return result is not None

    async def delete_message(self, chat_id: int, message_id: int) -> None:
        """Полностью удалить сообщение"""
        msg = await self.get_message(chat_id, message_id)
        if msg:
            await self.execute(
                "DELETE FROM media WHERE message_id = ?",
                (msg['id'],)
            )
        await self.execute(
            """DELETE FROM messages
               WHERE message_id = ? AND conversation_id IN
               (SELECT id FROM conversations WHERE chat_id = ?)""",
            (message_id, chat_id)
        )

    # ===== MESSAGE EDITS =====
    async def create_message_edit(
            self,
            chat_id: int,
            message_id: int,
            old_text: Optional[str] = None,
            old_caption: Optional[str] = None
    ) -> None:
        """Сохранить старую версию при редактировании"""
        now = datetime.now().isoformat()
        await self.execute(
            """INSERT INTO message_edits (chat_id, message_id, old_text, old_caption, edited_at)
               VALUES (?, ?, ?, ?, ?)""",
            (chat_id, message_id, old_text, old_caption, now)
        )

    async def get_message_edits(self, chat_id: int, message_id: int) -> List[aiosqlite.Row]:
        """Получить историю редакций сообщения"""
        return await self.fetchall(
            "SELECT * FROM message_edits WHERE chat_id = ? AND message_id = ? ORDER BY edited_at DESC",
            (chat_id, message_id)
        )

    # ===== GPT =====
    async def get_gpt_context(self, conversation_id: int, limit: int = 20) -> List[aiosqlite.Row]:
        """Получить контекст для GPT"""
        messages = await self.get_last_messages(conversation_id, limit)
        return list(reversed(messages))

    async def clear_gpt_context(self, conversation_id: int) -> None:
        """Очистить контекст GPT (пометить все как удалённые)"""
        await self.execute(
            "UPDATE messages SET is_deleted = 1 WHERE conversation_id = ?",
            (conversation_id,)
        )

    async def set_ai_mode(self, chat_id: int, mode: str) -> None:
        """Установить режим AI"""
        await self.execute(
            "UPDATE conversations SET system_prompt = ? WHERE chat_id = ?",
            (mode, chat_id)
        )

    # ===== WELCOME SYSTEM =====
    async def should_send_welcome(self, chat_id: int, timeout_hours: int = 24) -> bool:
        """Проверить, нужно ли отправлять приветствие"""
        conv = await self.get_conversation(chat_id)
        if not conv or not conv['last_message_at']:
            return True

        last_time = datetime.fromisoformat(conv['last_message_at'])
        timeout = timedelta(hours=timeout_hours)
        return datetime.now() - last_time > timeout

    async def update_welcome_timestamp(self, chat_id: int) -> None:
        """Обновить время последнего приветствия"""
        await self.update_last_message_time(chat_id)

    # ===== STATISTICS =====
    async def get_message_count(self, conversation_id: int) -> int:
        """Получить количество активных сообщений"""
        result = await self.fetchone(
            "SELECT COUNT(*) as count FROM messages WHERE conversation_id = ? AND is_deleted = 0",
            (conversation_id,)
        )
        return result['count'] if result else 0

    async def get_deleted_count(self, conversation_id: int) -> int:
        """Получить количество удалённых сообщений"""
        result = await self.fetchone(
            "SELECT COUNT(*) as count FROM messages WHERE conversation_id = ? AND is_deleted = 1",
            (conversation_id,)
        )
        return result['count'] if result else 0

    async def get_active_conversations(self, owner_id: int) -> int:
        """Получить количество активных бесед"""
        result = await self.fetchone(
            "SELECT COUNT(*) as count FROM conversations WHERE user_id = ? AND is_blocked = 0",
            (owner_id,)
        )
        return result['count'] if result else 0

    # ===== SEARCH =====
    async def search_messages(self, conversation_id: int, query: str) -> List[aiosqlite.Row]:
        """Поиск по сообщениям"""
        return await self.fetchall(
            """SELECT * FROM messages
               WHERE conversation_id = ? AND is_deleted = 0
               AND (text LIKE ? OR caption LIKE ?)
               ORDER BY created_at DESC""",
            (conversation_id, f"%{query}%", f"%{query}%")
        )

    async def search_deleted_messages(self, conversation_id: int, query: str) -> List[aiosqlite.Row]:
        """Поиск по удалённым сообщениям"""
        return await self.fetchall(
            """SELECT * FROM messages
               WHERE conversation_id = ? AND is_deleted = 1
               AND (text LIKE ? OR caption LIKE ?)
               ORDER BY created_at DESC""",
            (conversation_id, f"%{query}%", f"%{query}%")
        )

    # ===== EXPORT =====
    async def export_conversation(self, conversation_id: int) -> Dict[str, Any]:
        """Экспортировать всю беседу"""
        conv = await self.get_conversation_by_id(conversation_id)
        if not conv:
            return {}

        messages = await self.get_messages(conversation_id)

        return {
            'conversation': {
                'id': conv['id'],
                'chat_id': conv['chat_id'],
                'user_id': conv['user_id'],
                'username': conv['username'],
                'full_name': conv['full_name'],
                'created_at': conv['created_at']
            },
            'messages': [
                {
                    'id': msg['message_id'],
                    'sender_id': msg['sender_id'],
                    'sender_role': msg['sender_role'],
                    'text': msg['text'],
                    'caption': msg['caption'],
                    'content_type': msg['content_type'],
                    'created_at': msg['created_at']
                }
                for msg in messages
            ]
        }

    # ===== MEDIA =====
    async def save_media(self, message_id: int, file_id: str, media_type: str) -> None:
        """Сохранить медиа файл"""
        now = datetime.now().isoformat()
        await self.execute(
            "INSERT INTO media (message_id, file_id, media_type, saved_at) VALUES (?, ?, ?, ?)",
            (message_id, file_id, media_type, now)
        )

    async def get_media(self, message_id: int) -> Optional[aiosqlite.Row]:
        """Получить медиа файл сообщения"""
        return await self.fetchone(
            "SELECT * FROM media WHERE message_id = ?",
            (message_id,)
        )

    # ===== HELPERS =====
    async def get_or_create_conversation(
            self,
            business_connection_id: str,
            chat_id: int,
            user_id: int,
            username: Optional[str],
            full_name: str
    ) -> aiosqlite.Row:
        """Получить беседу или создать новую"""
        conv = await self.get_conversation(chat_id)
        if not conv:
            await self.create_conversation(business_connection_id, chat_id, user_id, username, full_name)
            conv = await self.get_conversation(chat_id)
        return conv

    async def get_conversation_messages_for_gpt(
            self,
            conversation_id: int,
            limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Получить сообщения в формате для GPT"""
        messages = await self.get_gpt_context(conversation_id, limit)
        return [
            {
                'role': msg['sender_role'],
                'content': msg['text'] or msg['caption'] or ''
            }
            for msg in messages
        ]