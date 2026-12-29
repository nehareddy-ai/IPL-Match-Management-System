
from fastapi import APIRouter, Depends, Form, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import Player, Team

router = APIRouter(prefix="/players")
templates = Jinja2Templates(directory="templates")


# View all players
@router.get("/")
def players_page(
    request: Request,
    db: Session = Depends(get_db)
):
    players = db.query(Player).all()
    teams = db.query(Team).all()

    return templates.TemplateResponse(
        request=request,
        name="players.html",
        context={
            "players": players,
            "teams": teams
        }
    )


# Add player page
@router.get("/add")
def add_player_page(
    request: Request,
    db: Session = Depends(get_db)
):
    teams = db.query(Team).all()

    return templates.TemplateResponse(
        request=request,
        name="add_player.html",
        context={
            "teams": teams,
            "players": db.query(Player).all()
        }
    )


# Save new player
@router.post("/add")
def add_player(
    player_name: str = Form(...),
    age: int = Form(...),
    player_role: str = Form(...),
    nationality: str = Form(...),
    team_id: int = Form(...),
    db: Session = Depends(get_db)
):
    team = db.query(Team).filter(
        Team.id == team_id
    ).first()

    if not team:
        raise HTTPException(
            status_code=404,
            detail="Team not found"
        )

    player = Player(
        player_name=player_name,
        age=age,
        player_role=player_role,
        nationality=nationality,
        team_id=team_id
    )

    db.add(player)
    db.commit()

    return RedirectResponse(
        url="/players/",
        status_code=303
    )


# Delete player
@router.post("/{player_id}/delete")
def delete_player(
    player_id: int,
    db: Session = Depends(get_db)
):
    player = db.query(Player).filter(
        Player.id == player_id
    ).first()

    if not player:
        raise HTTPException(
            status_code=404,
            detail="Player not found"
        )

    db.delete(player)
    db.commit()

    return RedirectResponse(
        url="/players/",
        status_code=303
    )
