from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
from jose import JWTError, jwt
from fastapi.middleware.cors import CORSMiddleware

import models, schemas, auth, database

# Создание таблиц
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Auth System")

# CORS настройки для Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # В продакшене указать конкретный домен
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency для получения сессии БД
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Инициализация ролей при старте (простая реализация)
@app.on_event("startup")
def startup_event():
    db = database.SessionLocal()
    roles = ["admin", "manager", "user", "guest"]
    for r_name in roles:
        existing_role = db.query(models.Role).filter(models.Role.name == r_name).first()
        if not existing_role:
            new_role = models.Role(name=r_name, description=f"Роль {r_name}")
            db.add(new_role)
    db.commit()
    db.close()

# --- AUTH & USERS ---

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username, roles=payload.get("roles", []))
    except JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    return user

async def check_role(user: models.User, required_role: str):
    user_role_names = [r.name for r in user.roles]
    if "admin" in user_role_names: # Admin can do anything
        return True
    if required_role not in user_role_names:
        raise HTTPException(status_code=403, detail="Недостаточно прав")
    return True

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    role_names = [role.name for role in user.roles]
    access_token = auth.create_access_token(
        data={"sub": user.username, "roles": role_names}
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/register", response_model=schemas.User)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pw = auth.get_password_hash(user.password)
    new_user = models.User(email=user.email, username=user.username, hashed_password=hashed_pw)
    
    # По умолчанию присваиваем роль 'user'
    default_role = db.query(models.Role).filter(models.Role.name == "user").first()
    if default_role:
        new_user.roles.append(default_role)
        
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.get("/users/me", response_model=schemas.User)
async def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user

# --- ЗАЩИЩЕННЫЕ МАРШРУТЫ ПО РОЛЯМ ---

@app.get("/admin/users", dependencies=[Depends(lambda u=Depends(get_current_user): check_role(u, "admin"))])
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users

@app.get("/manager/dashboard", dependencies=[Depends(lambda u=Depends(get_current_user): check_role(u, "manager"))])
def manager_dashboard():
    return {"message": "Добро пожаловать в панель менеджера"}
