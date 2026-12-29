
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Team

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# --------------------------------
# 1. View All IPL Teams
# --------------------------------
@router.get("/teams")
def view_teams(
    request: Request,
    db: Session = Depends(get_db)
):
    teams = db.query(Team).order_by(Team.id).all()

    return templates.TemplateResponse(
        request=request,
        name="teams.html",
        context={"teams": teams}
    )


# --------------------------------
# 2. Open Add Team Page
# --------------------------------
@router.get("/teams/add")
def add_team_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="add_team.html",
        context={}
    )


# --------------------------------
# 3. Save New IPL Team
# --------------------------------
@router.post("/teams/add")
def add_team(
    team_name: str = Form(...),
    short_name: str = Form(...),
    city: str = Form(""),
    captain: str = Form(""),
    logo: str = Form(""),
    db: Session = Depends(get_db)
):
    team_name = team_name.strip()
    short_name = short_name.strip().upper()
    city = city.strip()
    captain = captain.strip()
    logo = logo.strip()

    if not team_name or not short_name:
        raise HTTPException(
            status_code=400,
            detail="Team name and short name are required."
        )

    # Check duplicate team name
    existing_team = db.query(Team).filter(
        Team.team_name == team_name
    ).first()

    if existing_team:
        raise HTTPException(
            status_code=400,
            detail="Team name already exists."
        )

    # Check duplicate short name
    existing_short_name = db.query(Team).filter(
        Team.short_name == short_name
    ).first()

    if existing_short_name:
        raise HTTPException(
            status_code=400,
            detail="Short name already exists."
        )

    new_team = Team(
        team_name=team_name,
        short_name=short_name,
        city=city or None,
        captain=captain or None,
        logo=logo or None
    )

    try:
        db.add(new_team)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Team already exists. Please check the team name and short name."
        )

    return RedirectResponse(
        url="/teams",
        status_code=303
    )


# --------------------------------
# 4. Delete IPL Team
# --------------------------------
@router.post("/teams/delete/{team_id}")
def delete_team(
    team_id: int,
    db: Session = Depends(get_db)
):
    team = db.query(Team).filter(
        Team.id == team_id
    ).first()

    if team is None:
        raise HTTPException(
            status_code=404,
            detail="Team not found."
        )

    try:
        db.delete(team)
        db.commit()

        return RedirectResponse(
            url="/teams",
            status_code=303
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=(
                "Cannot delete this team because it is linked "
                "to players or matches. Remove or reassign those "
                "records first."
            )
        )
