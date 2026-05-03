from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from database import Base, engine, SessionLocal
from models import User
from auth import hash_password, verify_password, create_token
from dependencies import get_current_user, require_role
from blacklist import add_to_blacklist

app = FastAPI()
security = HTTPBearer()


# Create DB tables
Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/register")
def register(username: str, password: str, role: str, db=Depends(get_db)):
    if role not in ["admin", "user"]:
        raise HTTPException(status_code=400, detail="Role must be 'admin' or 'user'")

    existing = db.query(User).filter(User.username == username).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    new_user = User(
        username=username,
        password=hash_password(password),
        role=role
    )

    db.add(new_user)
    db.commit()

    return {"message": "User created"}


@app.post("/login")
def login(username: str, password: str, db=Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token({
        "username": user.username,
        "role": user.role
    })

    return {"access_token": token}


@app.get("/profile")
def profile(user=Depends(get_current_user)):
    return {"user": user}


@app.post("/logout")
def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    add_to_blacklist(token)
    return {"message": "Logged out"}


@app.delete("/user/{user_id}")
def delete_user(user_id: int, db=Depends(get_db), user=Depends(require_role("admin"))):
    target = db.query(User).filter(User.id == user_id).first()

    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(target)
    db.commit()

    return {"message": "User deleted"}


