from threading import RLock


class ContextManager:

    MAX_MESSAGES = 10

    def __init__(self):
        self.conversations = {}
        self.lock = RLock()

    def get_history(self, session_id: str) -> list:

        with self.lock:
            return [
                message.copy()
                for message in self.conversations.get(session_id, [])
            ]

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str
    ):

        with self.lock:

            if session_id not in self.conversations:
                self.conversations[session_id] = []

            self.conversations[session_id].append({
                "role": role,
                "content": content
            })

            self.conversations[session_id] = (
                self.conversations[session_id][-self.MAX_MESSAGES:]
            )

    def clear_history(self, session_id: str):

        with self.lock:
            self.conversations.pop(session_id, None)


context_manager = ContextManager()