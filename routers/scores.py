
from decimal import Decimal, InvalidOperation
import re

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import Match, Team, InningsScore

router = APIRouter(prefix="/scores")
templates = Jinja2Templates(directory="templates")


# View match scores
@router.get("/{match_id}")
def view_scores(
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

    scores = db.query(InningsScore).filter(
        InningsScore.match_id == match_id
    ).order_by(InningsScore.innings_number).all()

    teams = db.query(Team).filter(
        Team.id.in_([match.team1_id, match.team2_id])
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="match_scores.html",
        context={
            "match": match,
            "scores": scores,
            "teams": teams
        }
    )


# Save or update innings score
@router.post("/{match_id}")
def save_score(
    match_id: int,
    innings_number: int = Form(...),
    batting_team_id: int = Form(...),
    total_runs: int = Form(...),
    wickets: int = Form(...),
    overs: str = Form(...),
    extras: int = Form(0),
    db: Session = Depends(get_db)
):

    # Check match
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    # Check innings
    if innings_number not in [1, 2]:
        raise HTTPException(
            status_code=400,
            detail="Invalid innings number"
        )

    # Check batting team
    if batting_team_id not in [match.team1_id, match.team2_id]:
        raise HTTPException(
            status_code=400,
            detail="Invalid batting team"
        )

    # Check runs, wickets and extras
    if total_runs < 0 or extras < 0:
        raise HTTPException(
            status_code=400,
            detail="Runs and extras cannot be negative"
        )

    if wickets < 0 or wickets > 10:
        raise HTTPException(
            status_code=400,
            detail="Wickets must be between 0 and 10"
        )

    # Validate cricket overs format
    overs = overs.strip()

    if not re.fullmatch(r"\d{1,2}(\.[0-5])?", overs):
        raise HTTPException(
            status_code=400,
            detail="Invalid overs. Enter format like 10.3 or 19.5"
        )

    try:
        overs_value = Decimal(overs)
    except InvalidOperation:
        raise HTTPException(
            status_code=400,
            detail="Invalid overs value"
        )

    if overs_value > Decimal("20.0"):
        raise HTTPException(
            status_code=400,
            detail="Maximum overs allowed is 20.0"
        )

    # 20 overs cannot have extra balls
    if overs_value == Decimal("20") and "." in overs:
        if Decimal(overs.split(".")[1]) != 0:
            raise HTTPException(
                status_code=400,
                detail="Overs cannot exceed 20.0"
            )

    # Find existing innings score
    score = db.query(InningsScore).filter(
        InningsScore.match_id == match_id,
        InningsScore.innings_number == innings_number
    ).first()

    if score:

        score.batting_team_id = batting_team_id
        score.total_runs = total_runs
        score.wickets = wickets
        score.overs = overs_value
        score.extras = extras

    else:

        score = InningsScore(
            match_id=match_id,
            innings_number=innings_number,
            batting_team_id=batting_team_id,
            total_runs=total_runs,
            wickets=wickets,
            overs=overs_value,
            extras=extras
        )

        db.add(score)

    db.commit()

    return RedirectResponse(
        url=f"/scores/{match_id}",
        status_code=303
    )
