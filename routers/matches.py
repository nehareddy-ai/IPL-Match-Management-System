
from datetime import datetime

from fastapi import APIRouter, Depends, Form, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import Match, Team, InningsScore

router = APIRouter(prefix="/matches")
templates = Jinja2Templates(directory="templates")


# View all matches
@router.get("")
def matches_page(request: Request, db: Session = Depends(get_db)):

    matches = db.query(Match).all()

    teams = db.query(Team).all()

    team_dict = {
        team.id: team.team_name
        for team in teams
    }

    for match in matches:

        # Get team names
        match.team1_name = team_dict.get(match.team1_id, "Unknown")
        match.team2_name = team_dict.get(match.team2_id, "Unknown")

        # Get innings scores
        scores = db.query(InningsScore).filter(
            InningsScore.match_id == match.id
        ).order_by(InningsScore.innings_number).all()

        match.innings_scores = scores

        # Get winner name
        match.winner_name = team_dict.get(
            match.winner_team_id,
            "Not decided"
        )

    return templates.TemplateResponse(
        request=request,
        name="matches.html",
        context={"matches": matches}
    )


# Open Add Match page
@router.get("/add")
def add_match_page(request: Request, db: Session = Depends(get_db)):

    teams = db.query(Team).all()

    return templates.TemplateResponse(
        request=request,
        name="add_matches.html",
        context={"teams": teams}
    )


# Save new match
@router.post("/add")
def add_match(
    match_number: int = Form(...),
    season: int = Form(...),
    team1_id: int = Form(...),
    team2_id: int = Form(...),
    match_date: str = Form(...),
    venue: str = Form(...),
    db: Session = Depends(get_db)
):

    if team1_id == team2_id:
        raise HTTPException(
            status_code=400,
            detail="Both teams cannot be the same"
        )

    match = Match(
        match_number=match_number,
        season=season,
        team1_id=team1_id,
        team2_id=team2_id,
        match_date=datetime.fromisoformat(match_date),
        venue=venue,
        status="upcoming"
    )

    db.add(match)
    db.commit()

    return RedirectResponse(
        url="/matches",
        status_code=303
    )


# Open Update Match Result page
@router.get("/{match_id}/result")
def update_result_page(
    match_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    teams = db.query(Team).filter(
        Team.id.in_([match.team1_id, match.team2_id])
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="update_match_result.html",
        context={
            "match": match,
            "teams": teams
        }
    )


# Save Match Result
@router.post("/{match_id}/result")
def update_match_result(
    match_id: int,
    status: str = Form(...),
    winner_team_id: str = Form(""),
    result_description: str = Form(""),
    db: Session = Depends(get_db)
):

    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    if status not in ["upcoming", "live", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid match status"
        )

    winner_id = int(winner_team_id) if winner_team_id else None

    if winner_id is not None and winner_id not in [
        match.team1_id,
        match.team2_id
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid winning team"
        )

    if status != "completed":
        winner_id = None

    match.status = status
    match.winner_team_id = winner_id
    match.result_description = result_description or None

    db.commit()

    return RedirectResponse(
        url="/matches",
        status_code=303
    )

# Delete Match
@router.post("/{match_id}/delete")
def delete_match(
    match_id: int,
    db: Session = Depends(get_db)
):

    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    # Delete innings scores first
    db.query(InningsScore).filter(
        InningsScore.match_id == match_id
    ).delete(synchronize_session=False)

    # Delete match
    db.delete(match)
    db.commit()

    return RedirectResponse(
        url="/matches",
        status_code=303
    )
