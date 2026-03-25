print("Тест работает!")

try:
    from base_module import AbstractModule
    print("Успех! base_module.py найден и импортирован.")
except ModuleNotFoundError as e:
    print("Ошибка:", e)
    print("Проверь, лежит ли base_module.py в той же папке, что и test.py")
    print("Имя файла должно быть точно base_module.py (с подчёркиванием)")