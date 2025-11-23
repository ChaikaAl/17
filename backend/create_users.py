from database import SessionLocal, engine
import models
from auth import get_password_hash

# Убедимся, что таблицы существуют
models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

def create_test_user(username, password, role_name):
    # Проверка на существование
    if db.query(models.User).filter(models.User.username == username).first():
        print(f"Пользователь {username} уже существует")
        return

    # Получаем роль
    role = db.query(models.Role).filter(models.Role.name == role_name).first()
    if not role:
        print(f"Роль {role_name} не найдена (запустите сначала сервер main.py, чтобы создать роли)")
        return

    # Создаем пользователя
    user = models.User(
        username=username,
        email=f"{username}@example.com",
        hashed_password=get_password_hash(password)
    )
    user.roles.append(role)
    db.add(user)
    db.commit()
    print(f"Создан пользователь: {username} / {password} [{role_name}]")

# Создаем 3 пользователей
create_test_user("admin", "admin123", "admin")
create_test_user("manager", "manager123", "manager")
create_test_user("user", "user123", "user")

db.close()
