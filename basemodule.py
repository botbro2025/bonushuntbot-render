class AbstractModule:
    def __init__(self, module_name: str):
        self.name = module_name

    async def parse(self):
        return []

    def validate(self, item):
        return True

    def format_message(self, item):
        return "Тестовое сообщение"