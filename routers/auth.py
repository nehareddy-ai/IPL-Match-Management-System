
from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from database import get_db
from models import User

router = APIRouter()
templates = Jinja2Templates(directory="templates")

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# Registration page
@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )


# Save registered user
@router.post("/register")
def register_user(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        (User.username == username) |
        (User.email == email)
    ).first()

    if existing_user:
        return RedirectResponse(
            url="/register",
            status_code=303
        )

    hashed_password = pwd_context.hash(password)

    user = User(
        username=username,
        email=email,
        password_hash=hashed_password,
        role="user"
    )

    db.add(user)
    db.commit()

    return RedirectResponse(
        url="/login",
        status_code=303
    )


# Login page
@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


# Verify login
@router.post("/login")
def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == username
    ).first()

    if not user or not pwd_context.verify(
        password,
        user.password_hash
    ):
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    request.session["user_id"] = user.id
    request.session["username"] = user.username
    request.session["role"] = user.role

    return RedirectResponse(
        url="/",
        status_code=303
    )


# Logout
@router.get("/logout")
def logout(request: Request):
    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=303
    )
