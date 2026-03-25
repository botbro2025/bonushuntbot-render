print("Тест запущен — я вижу текущую папку")

import os
print("Текущая папка:", os.getcwd())  # покажет D:\BonusHuntBot

print("\nВсе файлы в корне:")
for f in os.listdir("."):
    if f.endswith(".py"):
        print(" -", f)

try:
    from basemodule import AbstractModule  # ← имя после переименования
    print("УСПЕХ! basemodule.py найден и импортирован.")
    print("Класс AbstractModule существует.")
except ModuleNotFoundError as e:
    print("ОШИБКА:", e)
    print("Значит файл basemodule.py либо не существует, либо повреждён.")
except Exception as e:
    print("Другая ошибка:", e)