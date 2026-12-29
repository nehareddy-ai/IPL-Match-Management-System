from decimal import Decimal

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import Team, Match, InningsScore

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# Convert cricket overs into balls
def overs_to_balls(overs):
    value = Decimal(str(overs))
    whole_overs = int(value)
    balls = int((value - whole_overs) * 10)

    return (whole_overs * 6) + balls


# Calculate NRR
def calculate_nrr(runs_for, balls_faced, runs_against, balls_bowled):

    if balls_faced == 0 or balls_bowled == 0:
        return 0.000

    run_rate_for = (runs_for * 6) / balls_faced
    run_rate_against = (runs_against * 6) / balls_bowled

    return round(run_rate_for - run_rate_against, 3)


# IPL Points Table
@router.get("/points-table")
def points_table(
    request: Request,
    db: Session = Depends(get_db)
):

    teams = db.query(Team).all()

    matches = db.query(Match).filter(
        Match.status == "completed"
    ).all()

    points_data = []

    for team in teams:

        played = 0
        wins = 0
        losses = 0
        no_results = 0
        points = 0

        runs_for = 0
        runs_against = 0
        balls_faced = 0
        balls_bowled = 0

        for match in matches:

            if team.id not in [match.team1_id, match.team2_id]:
                continue

            played += 1

            # Match result
            if match.winner_team_id == team.id:
                wins += 1
                points += 2

            elif match.winner_team_id is None:
                no_results += 1
                points += 1

            else:
                losses += 1

            # Get innings scores
            scores = db.query(InningsScore).filter(
                InningsScore.match_id == match.id
            ).all()

            for score in scores:

                score_balls = overs_to_balls(score.overs)

                if score.batting_team_id == team.id:

                    runs_for += score.total_runs

                    # All-out innings count as 20 overs
                    if score.wickets == 10:
                        balls_faced += 120
                    else:
                        balls_faced += score_balls

                else:

                    runs_against += score.total_runs

                    if score.wickets == 10:
                        balls_bowled += 120
                    else:
                        balls_bowled += score_balls

        nrr = calculate_nrr(
            runs_for,
            balls_faced,
            runs_against,
            balls_bowled
        )

        points_data.append({
            "team_name": team.team_name,
            "played": played,
            "wins": wins,
            "losses": losses,
            "no_results": no_results,
            "points": points,
            "nrr": nrr
        })

    # Sort by points, then NRR
    points_data.sort(
        key=lambda x: (x["points"], x["nrr"]),
        reverse=True
    )

    return templates.TemplateResponse(
        request=request,
        name="points_table.html",
        context={
            "points_data": points_data
        }
    )