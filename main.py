
import os

from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import text
from starlette.middleware.sessions import SessionMiddleware

from database import Base, engine, get_db
import models

# Import routers
from routers import teams
from routers import players
from routers import matches
from routers import points_table
from routers import auth
from routers import scores


# Create FastAPI application
app = FastAPI(
    title="IPL Match Management System",
    description="IPL Teams, Players, Matches and Scores",
    version="1.0.0"
)


# Enable login sessions
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv(
        "SESSION_SECRET",
        "ipl-manager-secret-change-this-before-deployment"
    )
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Connect static folder
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# Connect templates folder
templates = Jinja2Templates(directory="templates")


# Register routers
app.include_router(auth.router)
app.include_router(teams.router)
app.include_router(players.router)
app.include_router(matches.router)
app.include_router(points_table.router)
app.include_router(scores.router)


# =====================================
# HOME PAGE - IPL 2027 WELCOME
# =====================================

@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# =====================================
# ADMIN DASHBOARD
# =====================================

@app.get("/dashboard")
def dashboard(
    request: Request,
    db: Session = Depends(get_db)
):

    total_teams = db.query(models.Team).count()

    total_players = db.query(models.Player).count()

    total_matches = db.query(models.Match).count()

    completed_matches = db.query(models.Match).filter(
        models.Match.status == "completed"
    ).count()

    live_matches = db.query(models.Match).filter(
        models.Match.status == "live"
    ).count()

    upcoming_matches = db.query(models.Match).filter(
        models.Match.status == "upcoming"
    ).count()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "total_teams": total_teams,
            "total_players": total_players,
            "total_matches": total_matches,
            "completed_matches": completed_matches,
            "live_matches": live_matches,
            "upcoming_matches": upcoming_matches
        }
    )


# =====================================
# DATABASE CONNECTION TEST
# =====================================

@app.get("/database-test")
def database_test(db: Session = Depends(get_db)):

    database_name = db.execute(
        text("SELECT DATABASE()")
    ).scalar()

    return {
        "message": "MySQL connected successfully",
        "database": database_name
    }


# =====================================
# API HOME
# =====================================

@app.get("/api")
def api_home():

    return {
        "project": "IPL Match Management System",
        "status": "Running"
    }
