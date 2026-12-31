import os
import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import FastAPI
from app.models.community_post import CommunityPost
from app.models.assessment_answer import AssessmentAnswer
from app.models.health_score_history import HealthScoreHistory
from app.models.goal import Goal
from datetime import date
from fastapi.responses import HTMLResponse
from fastapi import Form

from app.database.database import SessionLocal
from app import pages
from app.scoring import score_answers
from app.security import require_admin_dependency
from app import reminders
from app.models.subscriber import Subscriber
from fastapi.responses import RedirectResponse, Response
from app import auth
from app.models.user import User
from app.models.auth_tables import LoginLink, MemberSession
from app.models.win_post import WinPost
from app.models.win_extras import WinCheer, WinReply
from app.models.weekly_checkin import WeeklyCheckin
from app.models.saved_score import SavedScore
from app.models.member_goal import MemberGoal, GoalEntry
from app.models.member_bill import MemberBill
from app import bills as member_bills
from app.models.member_plan import MemberPlan
from app.models.bill_reminder import BillReminderSetting, BillReminderSent
from app import plus
from app import bill_reminders
from app import report as monthly_report
from app.models.report_setting import ReportEmailSetting
from app import goals as member_goals
from app import history
from app import checkins
from app import plan as action_plan
from app import learn as learn_library
from app.models.daily_count import DailyCount
from app import stats as site_stats
from app import share
from sqlalchemy import func
from app import wins
from fastapi.responses import PlainTextResponse
from fastapi import Request
from app import mailer
from fastapi import Depends, HTTPException
from starlette.concurrency import run_in_threadpool

# Pages that read or change saved data need the owner's key (see app/security.py).
ADMIN_ONLY = [Depends(require_admin_dependency())]

app = FastAPI(
    title="Earned100 API",
    version="0.1"
)


_tables_ready = False


def create_missing_tables():
    """Create any missing tables when a database is configured.

    Runs at startup, and again before the next database use if startup
    couldn't reach the database (for example, a password fixed later).
    It never changes or deletes existing tables, and if the database
    can't be reached the site still starts; only the database pages fail.
    Returns True once the tables are ready.
    """
    global _tables_ready
    if _tables_ready or not os.environ.get("DATABASE_URL"):
        return _tables_ready
    try:
        from app.models.user import Base
        from app.database.database import engine
        Base.metadata.create_all(engine)
        _tables_ready = True
        print("Database tables are ready.")
    except Exception as exc:  # keep the site up even if the database isn't
        original = getattr(exc, "orig", None) or exc
        lines = str(original).strip().splitlines()
        print(f"Could not create database tables: {type(original).__name__}: {lines[0] if lines else ''}")
    return _tables_ready


create_missing_tables()

users = []


@app.get("/", response_class=HTMLResponse)
def home():
    return pages.home_page()


@app.get("/privacy", response_class=HTMLResponse)
def privacy():
    return pages.privacy_page()


@app.get("/users", dependencies=ADMIN_ONLY)
def get_users():
    return users

@app.post("/users", dependencies=ADMIN_ONLY)
def create_user(email: str):
    user = {"email": email}
    users.append(user)
    return user

@app.get("/momentum")
def momentum():
    return {
        "score": 100,
        "level": "Steadying",
        "streak": 1
    }


@app.post("/posts", dependencies=ADMIN_ONLY)
def create_post(
    user_id: int,
    post_type: str,
    title: str,
    content: str
):
    db = SessionLocal()

    post = CommunityPost(
        user_id=user_id,
        post_type=post_type,
        title=title,
        content=content
    )

    db.add(post)
    db.commit()
    db.refresh(post)

    db.close()

    return {
        "message": "Post created",
        "post_id": post.id
    }

@app.get("/posts", dependencies=ADMIN_ONLY)
def get_posts():
    db = SessionLocal()

    posts = db.query(CommunityPost).all()

    result = []

    for post in posts:
        result.append({
            "id": post.id,
            "user_id": post.user_id,
            "type": post.post_type,
            "title": post.title,
            "content": post.content,
            "likes": post.likes
        })

    db.close()

    return result

@app.post("/comments", dependencies=ADMIN_ONLY)
def create_comment(
    post_id: int,
    user_id: int,
    content: str
):
    return {
        "message": "Comment created"
    }

@app.get("/comments", dependencies=ADMIN_ONLY)
def get_comments():
    return []

@app.post("/posts/{post_id}/like", dependencies=ADMIN_ONLY)
def like_post(post_id: int):

    return {
        "message": f"Post {post_id} liked"
    }

post_templates = [
    {
        "type": "small_win",
        "title": "Celebrate a Small Win",
        "questions": [
            "What did you accomplish today?",
            "Why is this meaningful to you?",
            "What is your next step?"
        ]
    },
    {
        "type": "progress_update",
        "title": "Share Progress",
        "questions": [
            "What goal are you working on?",
            "Where did you start?",
            "Where are you now?",
            "What is your next milestone?"
        ]
    },
    {
        "type": "lesson_learned",
        "title": "Share a Lesson",
        "questions": [
            "What did you learn?",
            "What mistake did you avoid or fix?",
            "How can others benefit from this lesson?"
        ]
    },
    {
        "type": "challenge",
        "title": "Start a Challenge",
        "questions": [
            "What challenge are you taking on?",
            "How long will it last?",
            "What result are you hoping for?"
        ]
    },
    {
        "type": "milestone",
        "title": "Celebrate a Milestone",
        "questions": [
            "What milestone did you reach?",
            "How long did it take?",
            "What advice would you give others?"
        ]
    }
]


@app.get("/templates")
def get_templates():
    return post_templates

@app.put("/posts/{post_id}", dependencies=ADMIN_ONLY)
def edit_post(
    post_id: int,
    title: str,
    content: str
):
    db = SessionLocal()

    post = db.query(CommunityPost).filter(
        CommunityPost.id == post_id
    ).first()

    if not post:
        db.close()
        return {"error": "Post not found"}

    post.title = title
    post.content = content

    db.commit()
    db.refresh(post)
    db.close()

    return {
        "message": "Post updated",
        "post_id": post.id
    }


@app.put("/posts/{post_id}/type", dependencies=ADMIN_ONLY)
def update_type(
    post_id: int,
    post_type: str
):
    ...

assessment_questions = [
    {
        "category": "Safety",
        "question": "How much emergency savings do you currently have?",
        "max_points": 250
    },
    {
        "category": "Cash Flow",
        "question": "What percentage of your income do you save monthly?",
        "max_points": 200
    },
    {
        "category": "Debt Health",
        "question": "What is your current debt situation?",
        "max_points": 200
    },
    {
        "category": "Habits",
        "question": "Do you regularly budget and track spending?",
        "max_points": 150
    },
    {
        "category": "Credit Health",
        "question": "What is your approximate credit score?",
        "max_points": 100
    },
    {
        "category": "Wealth Building",
        "question": "Do you actively invest for the future?",
        "max_points": 100
    }
]

@app.get("/assessment/questions")
def get_questions():

    return assessment_questions

def calculate_points(question_id, answer):

    # Safety
    if question_id == 1:

        scores = {
            "$1-$499": 0,
            "$500-$999": 100,
            "1 Month": 150,
            "3 Months": 200,
            "6+ Months": 250
        }

        return scores.get(answer, 0)

    # Cash Flow
    elif question_id == 2:

        scores = {
            "0%": 0,
            "1-5%": 50,
            "6-10%": 100,
            "11-20%": 150,
            "20%+": 200
        }

        return scores.get(answer, 0)

    # Debt Health
    elif question_id == 3:

        scores = {
            "Behind on payments": 0,
            "High-interest debt growing": 50,
            "Making minimum payments": 100,
            "Actively reducing debt": 150,
            "No consumer debt": 200
        }

        return scores.get(answer, 0)

    # Habits
    elif question_id == 4:

        scores = {
            "No": 0,
            "Somewhat": 75,
            "Yes": 150
        }

        return scores.get(answer, 0)

    # Credit Health
    elif question_id == 5:

        scores = {
            "Below 580": 20,
            "580-669": 50,
            "670-739": 75,
            "740-799": 90,
            "800+": 100
        }

        return scores.get(answer, 0)

    # Wealth Building
    elif question_id == 6:

        scores = {
            "No investing": 0,
            "Retirement account started": 25,
            "Monthly contributions": 50,
            "Consistent investing 1+ year": 75,
            "Automated investing habit": 100
        }

        return scores.get(answer, 0)

    return 0


@app.post("/assessment/answer", dependencies=ADMIN_ONLY)
def submit_answer(
    user_id: int,
    question_id: int,
    answer: str
):

    points_awarded = calculate_points(
        question_id,
        answer
    )

    db = SessionLocal()

    existing = db.query(
        AssessmentAnswer
    ).filter(
        AssessmentAnswer.user_id == user_id,
        AssessmentAnswer.question_id == question_id
    ).first()

    if existing:

        existing.answer = answer
        existing.points_awarded = points_awarded

        db.commit()

        answer_id = existing.id

    else:

        response = AssessmentAnswer(
            user_id=user_id,
            question_id=question_id,
            answer=answer,
            points_awarded=points_awarded
        )

        db.add(response)

        db.commit()

        db.refresh(response)

        answer_id = response.id

    db.close()

    return {
        "message": "Answer saved",
        "answer_id": answer_id,
        "points_awarded": points_awarded
    }

@app.get("/assessment/answers", dependencies=ADMIN_ONLY)
def get_answers():

    db = SessionLocal()

    answers = db.query(
        AssessmentAnswer
    ).all()

    results = []

    for answer in answers:

        results.append({
            "id": answer.id,
            "user_id": answer.user_id,
            "question_id": answer.question_id,
            "answer": answer.answer,
            "points_awarded": answer.points_awarded
        })

    db.close()

    return results

@app.get("/healthscore/demo")
def demo_healthscore():
    return {
        "total_score": 472,
        "safety": 200,
        "cash_flow": 50,
        "debt_health": 75,
        "habits": 120,
        "credit_health": 27,
        "wealth_building": 0,
        "next_step": "Build a 1 month emergency fund"
    }


@app.get("/healthscore/{user_id}", dependencies=ADMIN_ONLY)
def calculate_healthscore(user_id: int):

    db = SessionLocal()

    answers = db.query(
        AssessmentAnswer
    ).filter(
        AssessmentAnswer.user_id == user_id
    ).all()

    safety = 0
    cash_flow = 0
    debt_health = 0
    habits = 0
    credit_health = 0
    wealth_building = 0

    for answer in answers:

        if answer.question_id == 1:
            safety = answer.points_awarded

        elif answer.question_id == 2:
            cash_flow = answer.points_awarded

        elif answer.question_id == 3:
            debt_health = answer.points_awarded

        elif answer.question_id == 4:
            habits = answer.points_awarded

        elif answer.question_id == 5:
            credit_health = answer.points_awarded

        elif answer.question_id == 6:
            wealth_building = answer.points_awarded

    total_score = (
        safety +
        cash_flow +
        debt_health +
        habits +
        credit_health +
        wealth_building
    )

    if total_score < 250:
        level = "Starting"
        next_step = "Build emergency savings"

    elif total_score < 500:
        level = "Steadying"
        next_step = "Increase savings rate"

    elif total_score < 750:
        level = "Building"
        next_step = "Accelerate wealth building"

    else:
        level = "Thriving"
        next_step = "Optimize long-term investing"

    db.close()

    return {
        "user_id": user_id,
        "total_score": total_score,
        "level": level,
        "next_step": next_step,
        "category_scores": {
            "safety": safety,
            "cash_flow": cash_flow,
            "debt_health": debt_health,
            "habits": habits,
            "credit_health": credit_health,
            "wealth_building": wealth_building
        }
    }

@app.post("/assessment/complete/{user_id}", dependencies=ADMIN_ONLY)
def complete_assessment(user_id: int):

    db = SessionLocal()

    answers = db.query(
        AssessmentAnswer
    ).filter(
        AssessmentAnswer.user_id == user_id
    ).all()

    if len(answers) < 6:

        db.close()

        return {
            "error": "Assessment incomplete",
            "answers_received": len(answers),
            "answers_required": 6
        }

    safety = 0
    cash_flow = 0
    debt_health = 0
    habits = 0
    credit_health = 0
    wealth_building = 0

    for answer in answers:

        if answer.question_id == 1:
            safety = answer.points_awarded

        elif answer.question_id == 2:
            cash_flow = answer.points_awarded

        elif answer.question_id == 3:
            debt_health = answer.points_awarded

        elif answer.question_id == 4:
            habits = answer.points_awarded

        elif answer.question_id == 5:
            credit_health = answer.points_awarded

        elif answer.question_id == 6:
            wealth_building = answer.points_awarded

    total_score = (
        safety +
        cash_flow +
        debt_health +
        habits +
        credit_health +
        wealth_building
    )

    if total_score < 250:
        level = "Starting"

    elif total_score < 500:
        level = "Steadying"

    elif total_score < 750:
        level = "Building"

    else:
        level = "Thriving"

    latest = db.query(
        HealthScoreHistory
    ).filter(
        HealthScoreHistory.user_id == user_id
    ).order_by(
        HealthScoreHistory.id.desc()
    ).first()

    if latest is None or latest.total_score != total_score:

        history = HealthScoreHistory(
            user_id=user_id,
            total_score=total_score,
            level=level,
            assessment_date=str(date.today())
        )

        db.add(history)

        db.commit()

    db.close()

    return {
        "message": "Assessment completed",
        "user_id": user_id,
        "total_score": total_score,
        "level": level,
        "category_scores": {
            "safety": safety,
            "cash_flow": cash_flow,
            "debt_health": debt_health,
            "habits": habits,
            "credit_health": credit_health,
            "wealth_building": wealth_building
        }
    }


@app.get("/healthscore/history/{user_id}", dependencies=ADMIN_ONLY)
def get_score_history(user_id: int):

    db = SessionLocal()

    scores = db.query(
        HealthScoreHistory
    ).filter(
        HealthScoreHistory.user_id == user_id
    ).all()
    results = []

    for score in scores:

        results.append({
            "score": score.total_score,
            "level": score.level,
            "date": score.assessment_date
        })

    db.close()

    return results

@app.get("/dashboard/{user_id}", response_class=HTMLResponse, dependencies=ADMIN_ONLY)
def dashboard(user_id: int):

    db = SessionLocal()

    latest_score = db.query(
        HealthScoreHistory
    ).filter(
        HealthScoreHistory.user_id == user_id
    ).order_by(
        HealthScoreHistory.id.desc()
    ).first()

    scores = db.query(
        HealthScoreHistory
    ).filter(
        HealthScoreHistory.user_id == user_id
    ).all()

    goals = db.query(
        Goal
    ).filter(
        Goal.user_id == user_id
    ).all()

    if not latest_score:

        db.close()

        return {
            "error": "No assessment history found"
        }

    previous_score = 0

    if len(scores) > 1:
        previous_score = scores[-2].total_score

    score_change = (
        latest_score.total_score -
        previous_score
    )

    if latest_score.total_score < 250:
        recommendation = "Build emergency savings"

    elif latest_score.total_score < 500:
        recommendation = "Increase monthly savings rate"

    elif latest_score.total_score < 750:
        recommendation = "Continue growing investments"

    else:
        recommendation = "Focus on wealth preservation"

    if latest_score.total_score < 250:
        next_level = 250

    elif latest_score.total_score < 500:
        next_level = 500

    elif latest_score.total_score < 750:
        next_level = 750

    else:
        next_level = 1000

    points_remaining = next_level - latest_score.total_score


    goal_summary = []

    for goal in goals:

        progress_percent = 0

        if goal.target_amount > 0:

            progress_percent = round(
                (goal.current_amount / goal.target_amount) * 100,
                1
            )

        goal_summary.append({
            "id": goal.id,
            "title": goal.title,
            "current_amount": goal.current_amount,
            "target_amount": goal.target_amount,
            "progress_percent": progress_percent,
            "status": goal.status
        })

    active_goals = len(
        [g for g in goals if g.status == "active"]
    )

    completed_goals = len(
        [g for g in goals if g.status == "completed"]
    )

    db.close()

    return f"""
    <html>

    <head>

    <title>Earned100 Dashboard</title>

    <style>

    body {{
        font-family: Arial, sans-serif;
        background: #f8f9fa;
        max-width: 1000px;
        margin: auto;
        padding: 40px;
    }}

    .card {{
        background: white;
        padding: 25px;
        border-radius: 12px;
        margin-bottom: 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,.1);
    }}

    .score {{
        font-size: 72px;
        color: #1f4e79;
        margin: 0;
    }}

    </style>

    </head>

    <body>

    <h1>Earned100 Dashboard</h1>

    <div class="card">

        <h2>Current Score</h2>

        <p class="score">
            {latest_score.total_score}
        </p>

        <h3>{latest_score.level}</h3>

    </div>

    <div class="card">

        <h2>Recommendation</h2>

        <p>{recommendation}</p>

    </div>

    <div class="card">

        <h2>Progress</h2>

        <p>
            Assessment Count: {len(scores)}
        </p>

        <p>
            Score Change: {score_change}
        </p>

    </div>

    <div class="card">

        <h2>Goals</h2>

        <p>
            Active Goals: {active_goals}
        </p>

        <p>
            Completed Goals: {completed_goals}
        </p>

    </div>

    </body>

    </html>
    """


@app.post("/goals", dependencies=ADMIN_ONLY)
def create_goal(
    user_id: int,
    title: str,
    target_amount: int
):

    db = SessionLocal()

    goal = Goal(
        user_id=user_id,
        title=title,
        target_amount=target_amount
    )

    db.add(goal)

    db.commit()

    db.refresh(goal)

    db.close()

    return {
        "message": "Goal created",
        "goal_id": goal.id
    }



@app.get("/goals/{user_id}", dependencies=ADMIN_ONLY)
def get_goals(user_id: int):

    db = SessionLocal()

    goals = db.query(
        Goal
    ).filter(
        Goal.user_id == user_id
    ).all()

    results = []

    for goal in goals:

        progress = 0

        if goal.target_amount > 0:
            progress = round(
                (goal.current_amount / goal.target_amount) * 100,
                1
            )

        results.append({
            "id": goal.id,
            "title": goal.title,
            "target_amount": goal.target_amount,
            "current_amount": goal.current_amount,
            "progress_percent": progress,
            "status": goal.status
        })

    db.close()

    return results

@app.put("/goals/{goal_id}", dependencies=ADMIN_ONLY)
def update_goal(
    goal_id: int,
    current_amount: int
):

    db = SessionLocal()

    goal = db.query(
        Goal
    ).filter(
        Goal.id == goal_id
    ).first()

    if not goal:

        db.close()

        return {
            "error": "Goal not found"
        }

    goal.current_amount = current_amount

    if current_amount >= goal.target_amount:
        goal.status = "completed"

    db.commit()

    db.refresh(goal)

    db.close()

    return {
        "message": "Goal updated",
        "goal_id": goal.id,
        "current_amount": goal.current_amount,
        "status": goal.status
    }

@app.get("/assessment", response_class=HTMLResponse)
def assessment():
    return pages.assessment_page()


@app.post("/results", response_class=HTMLResponse)
def results(
    request: Request,
    savings: str = Form(...),
    savings_rate: str = Form(...),
    debt_health: str = Form(...),
    budgeting: str = Form(...),
    credit_score: str = Form(...),
    investing: str = Form(...)
):
    answers = {
        "savings": savings,
        "savings_rate": savings_rate,
        "debt_health": debt_health,
        "budgeting": budgeting,
        "credit_score": credit_score,
        "investing": investing,
    }

    # Answers are used only to calculate the score; nothing is stored.
    try:
        result = score_answers(answers)
    except ValueError:
        return HTMLResponse(
            pages.assessment_page(
                error="Please answer every question, then calculate your score again.",
                previous=answers,
            ),
            status_code=400,
        )

    count_event("assessment")
    if current_member(request):
        save = "member"
    elif signin_enabled():
        save = "guest"
    else:
        save = None
    return pages.results_page(result, signup=reminders.signups_enabled(), save=save, answers=answers)


def db_error_summary(exc):
    """First line of the driver's message only, so logs never hold
    visitors' email addresses or the database password."""
    original = getattr(exc, "orig", None) or exc
    first_line = str(original).strip().splitlines()[0] if str(original).strip() else ""
    return f"{type(original).__name__}: {first_line}"


# ---- Monthly reminder signups ------------------------------------------
# Only the email address, signup date and an unsubscribe token are saved.

@app.post("/reminders", response_class=HTMLResponse)
def reminder_signup(
    email: str = Form(""),
    consent: str = Form("")
):
    if not reminders.signups_enabled():
        return HTMLResponse(pages.unsubscribed_page(False), status_code=404)

    cleaned = reminders.clean_email(email)

    if not cleaned:
        return HTMLResponse(
            pages.reminder_signup_page("Please enter a valid email address.", email),
            status_code=400,
        )

    if consent != "yes":
        return HTMLResponse(
            pages.reminder_signup_page("Please tick the box to confirm you want monthly reminders.", cleaned),
            status_code=400,
        )

    if not create_missing_tables():
        return HTMLResponse(pages.reminder_error_page(), status_code=503)

    db = SessionLocal()

    try:
        existing = db.query(Subscriber).filter(Subscriber.email == cleaned).first()

        # Same answer whether or not the email was already on the list,
        # so the form can't be used to check who has signed up.
        if not existing:
            db.add(Subscriber(
                email=cleaned,
                signed_up_on=str(date.today()),
                unsubscribe_token=reminders.new_token(),
            ))
            db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Reminder signup could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()

    return pages.reminder_done_page()


@app.get("/reminders/stop", response_class=HTMLResponse)
def reminder_stop_confirm(token: str = ""):
    # A button, not an instant unsubscribe, so email scanners that open
    # links can't remove people by accident.
    return pages.stop_confirm_page(token)


@app.post("/reminders/stop", response_class=HTMLResponse)
def reminder_stop(request: Request, token: str = Form("")):
    # Email apps' one-click "Unsubscribe" button posts to the link itself,
    # so the token can also arrive in the address.
    token = token or request.query_params.get("token", "")
    if not reminders.signups_enabled() or not token:
        return pages.unsubscribed_page(False)

    if not create_missing_tables():
        return HTMLResponse(pages.reminder_error_page(), status_code=503)

    db = SessionLocal()

    try:
        sub = db.query(Subscriber).filter(Subscriber.unsubscribe_token == token).first()
        found = sub is not None
        if found:
            db.delete(sub)
            db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Reminder stop could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()

    return pages.unsubscribed_page(found)


@app.get("/reminders/list", response_class=PlainTextResponse, dependencies=ADMIN_ONLY)
def reminder_list():
    """CSV of everyone on the reminder list, for the owner's email tool.
    Each row has the unsubscribe link to put in that person's email."""
    db = SessionLocal()

    try:
        subs = db.query(Subscriber).order_by(Subscriber.id).all()
        lines = ["email,signed_up_on,unsubscribe_link"]
        for sub in subs:
            lines.append(
                f"{sub.email},{sub.signed_up_on},https://earned100.com/reminders/stop?token={sub.unsubscribe_token}"
            )
    finally:
        db.close()

    return "\n".join(lines) + "\n"


@app.post("/reminders/send", dependencies=ADMIN_ONLY)
def reminder_send(confirm: str = ""):
    """Email this month's reminder to everyone on the list (owner's key).

    Without ?confirm=yes it only reports how many would be sent.
    """
    if not reminders.signups_enabled() or not create_missing_tables():
        return {"error": "database not set up"}

    db = SessionLocal()
    try:
        subs = [(s.email, s.unsubscribe_token) for s in db.query(Subscriber).order_by(Subscriber.id).all()]
    except Exception as exc:
        print(f"Reminder send could not reach the database: {db_error_summary(exc)}")
        return {"error": "database unavailable"}
    finally:
        db.close()

    if confirm != "yes":
        return {"would_send": min(len(subs), mailer.MAX_PER_RUN), "on_list": len(subs)}

    if not os.environ.get("RESEND_API_KEY"):
        return {"error": "RESEND_API_KEY is not set"}

    result = mailer.send_all(subs)
    print(f"Monthly reminders: {result}")
    return result


# ---- Free calculators ---------------------------------------------------
# Public pages. Nothing entered here is stored or logged.

from app import calculators as calc


@app.get("/calculators", response_class=HTMLResponse)
def calculators_home():
    return pages.calculators_page()


@app.get("/calculators/emergency-fund", response_class=HTMLResponse)
def emergency_fund_form():
    return pages.emergency_fund_page()


@app.post("/calculators/emergency-fund", response_class=HTMLResponse)
async def emergency_fund_result(request: Request):
    form = await request.form()
    values = {k: str(form.get(k, "")) for k in ("monthly_essentials", "current_savings", "monthly_saving", "target_months")}
    try:
        essentials = calc.parse_money(values["monthly_essentials"], "your monthly essential bills", allow_zero=False)
        current = calc.parse_money(values["current_savings"], "your current savings")
        monthly = calc.parse_money(values["monthly_saving"], "what you can save each month")
        months = 3 if values["target_months"] == "3" else 6
    except ValueError as exc:
        return HTMLResponse(pages.emergency_fund_page(values, error=str(exc)), status_code=400)
    result = calc.emergency_fund(essentials, current, monthly, months)
    return pages.emergency_fund_page(values, result)


@app.get("/calculators/debt-payoff", response_class=HTMLResponse)
def debt_payoff_form():
    return pages.debt_payoff_page()


@app.post("/calculators/debt-payoff", response_class=HTMLResponse)
async def debt_payoff_result(request: Request):
    form = await request.form()
    keys = ["extra"] + [f"{f}{i}" for i in range(1, pages.DEBT_ROWS + 1) for f in ("name", "balance", "apr", "minimum")]
    values = {k: str(form.get(k, ""))[:60] for k in keys}
    debts = []
    try:
        for i in range(1, pages.DEBT_ROWS + 1):
            row = [values[f"{f}{i}"].strip() for f in ("name", "balance", "apr", "minimum")]
            if not any(row[1:]):
                continue
            label = row[0] or f"Debt {i}"
            debts.append(calc.Debt(
                name=label if label not in [d.name for d in debts] else f"{label} ({i})",
                balance=calc.parse_money(row[1], f"the balance for {label}", allow_zero=False),
                apr=calc.parse_rate(row[2], f"the interest rate for {label}"),
                minimum=calc.parse_money(row[3], f"the minimum payment for {label}", allow_zero=False),
            ))
        if not debts:
            raise ValueError("Please enter at least one debt.")
        extra = calc.parse_money(values["extra"] or "0", "the extra monthly payment")
    except ValueError as exc:
        return HTMLResponse(pages.debt_payoff_page(values, error=str(exc)), status_code=400)
    result = calc.compare_methods(debts, extra)
    return pages.debt_payoff_page(values, result)


# ---- Member accounts: email sign-in links, no passwords ------------------
# Only SHA-256 hashes of sign-in links and session cookies are stored.



def signin_enabled():
    return bool(os.environ.get("DATABASE_URL") and os.environ.get("RESEND_API_KEY"))


def current_member(request: Request):
    """The signed-in member's email, or None."""
    member = current_member_record(request)
    return member[1] if member else None


def current_member_record(request: Request):
    """The signed-in member as (user id, email), or None."""
    cookie = request.cookies.get(auth.COOKIE_NAME, "")
    if not cookie or not os.environ.get("DATABASE_URL") or not create_missing_tables():
        return None
    db = SessionLocal()
    try:
        sess = db.query(MemberSession).filter(MemberSession.token_hash == auth.hash_secret(cookie)).first()
        if not sess or sess.expires_at <= auth.now():
            return None
        user = db.query(User).filter(User.id == sess.user_id).first()
        return (user.id, user.email) if user else None
    except Exception as exc:
        print(f"Session check could not reach the database: {db_error_summary(exc)}")
        return None
    finally:
        db.close()


@app.get("/signin", response_class=HTMLResponse)
def signin_form(request: Request):
    if not signin_enabled():
        return pages.signin_unavailable_page()
    if current_member(request):
        return RedirectResponse("/account", status_code=303)
    return pages.signin_page()


@app.post("/signin", response_class=HTMLResponse)
def signin_request(email: str = Form(""), age_ok: str = Form("")):
    if not signin_enabled():
        return pages.signin_unavailable_page()

    cleaned = reminders.clean_email(email)
    if not cleaned:
        return HTMLResponse(pages.signin_page("Please enter a valid email address.", email), status_code=400)
    if age_ok != "yes":
        # Accounts are for people 13 and older. Nothing is saved for anyone younger.
        return HTMLResponse(pages.signin_page(
            "Earned100 accounts are for people 13 and older. The assessment and calculators "
            "work without an account."), status_code=400)

    if not create_missing_tables():
        return HTMLResponse(pages.reminder_error_page(), status_code=503)

    # The same "check your email" page whatever happens next, so the form
    # can't be used to find out who has an account.
    db = SessionLocal()
    secret = None
    try:
        at = auth.now()
        # Tidy up: links and sessions that have expired are no use to anyone.
        db.query(LoginLink).filter(LoginLink.expires_at < at - 86400).delete()
        db.query(MemberSession).filter(MemberSession.expires_at < at).delete()

        recent = [row.created_at for row in
                  db.query(LoginLink).filter(LoginLink.email == cleaned).all()]
        if not auth.too_many_recent(recent, at):
            secret = auth.new_secret()
            db.add(LoginLink(
                email=cleaned,
                token_hash=auth.hash_secret(secret),
                created_at=at,
                expires_at=auth.link_expiry(at),
                used=0,
            ))
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Sign-in request could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()

    if secret:
        link = f"{mailer.SITE}/signin/verify?token={secret}"
        sent = mailer.send_via_resend(cleaned, mailer.build_signin_email(link),
                                      os.environ.get("RESEND_API_KEY", ""))
        if not sent:
            print("Sign-in email could not be sent.")

    return pages.signin_sent_page()


@app.get("/signin/verify", response_class=HTMLResponse)
def signin_confirm(token: str = ""):
    # A button, not an instant sign-in, so email scanners that open links
    # can't use up the one-time link before the member does.
    if not token:
        return pages.signin_expired_page()
    return pages.signin_confirm_page(token)


@app.post("/signin/verify")
def signin_verify(token: str = Form("")):
    if not signin_enabled() or not token:
        return HTMLResponse(pages.signin_expired_page(), status_code=400)
    if not create_missing_tables():
        return HTMLResponse(pages.reminder_error_page(), status_code=503)

    db = SessionLocal()
    try:
        link = db.query(LoginLink).filter(LoginLink.token_hash == auth.hash_secret(token)).first()
        if not link or not auth.is_usable(link.expires_at, link.used):
            return HTMLResponse(pages.signin_expired_page(), status_code=400)
        link.used = 1

        user = db.query(User).filter(User.email == link.email).first()
        if not user:
            user = User(email=link.email)
            db.add(user)
            db.flush()

        cookie = auth.new_secret()
        at = auth.now()
        db.add(MemberSession(
            user_id=user.id,
            token_hash=auth.hash_secret(cookie),
            created_at=at,
            expires_at=auth.session_expiry(at),
        ))
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Sign-in could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()

    response = RedirectResponse("/account", status_code=303)
    response.set_cookie(value=cookie, **auth.cookie_settings())
    return response


@app.get("/account", response_class=HTMLResponse)
def account(request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    user_id, email = member
    db = SessionLocal()
    summary = None
    try:
        mine = [_post_dict(p) for p in db.query(WinPost).filter(WinPost.user_id == user_id)
                .order_by(WinPost.id.desc()).all()]
        summary = _checkin_summary(db, user_id)
        scores = _my_scores(db, user_id)
        my_goals = _my_goals(db, user_id)
        my_bills = _my_bills(db, user_id)
        has_plus = member_has_plus(db, member)
    except Exception as exc:
        print(f"Account page could not reach the database: {db_error_summary(exc)}")
        mine, scores, my_goals, my_bills, has_plus = [], [], [], [], False
    finally:
        db.close()
    return pages.account_page(email, mine, is_site_owner(email), summary, scores, my_goals, my_bills,
                              plus=has_plus)


@app.post("/signout", response_class=HTMLResponse)
def signout(request: Request):
    cookie = request.cookies.get(auth.COOKIE_NAME, "")
    if cookie and os.environ.get("DATABASE_URL") and create_missing_tables():
        db = SessionLocal()
        try:
            db.query(MemberSession).filter(MemberSession.token_hash == auth.hash_secret(cookie)).delete()
            db.commit()
        except Exception as exc:
            db.rollback()
            print(f"Sign-out could not reach the database: {db_error_summary(exc)}")
        finally:
            db.close()
    response = HTMLResponse(pages.signed_out_page())
    response.delete_cookie(auth.COOKIE_NAME, path="/")
    return response


# ---- Wins wall -------------------------------------------------------------
# Members share wins; posts show only after the site owner approves them.
# The owner is whoever signs in with an address listed in OWNER_EMAIL.

def is_site_owner(email):
    return wins.is_owner(email, os.environ.get("OWNER_EMAIL", ""))


def _post_dict(p):
    return {"id": p.id, "post_type": p.post_type, "title": p.title, "body": p.body,
            "display_name": p.display_name, "level": p.level or "",
            "status": p.status, "created_at": p.created_at}


def _add_counts(db, posts, user_id=None):
    """Add cheer and approved-reply counts, and whether this member cheered."""
    ids = [p["id"] for p in posts]
    if not ids:
        return posts
    cheers = dict(db.query(WinCheer.post_id, func.count(WinCheer.id))
                  .filter(WinCheer.post_id.in_(ids)).group_by(WinCheer.post_id).all())
    replies = dict(db.query(WinReply.post_id, func.count(WinReply.id))
                   .filter(WinReply.post_id.in_(ids), WinReply.status == wins.APPROVED)
                   .group_by(WinReply.post_id).all())
    mine = set()
    if user_id is not None:
        mine = {pid for (pid,) in db.query(WinCheer.post_id)
                .filter(WinCheer.post_id.in_(ids), WinCheer.user_id == user_id).all()}
    for p in posts:
        p["cheers"] = cheers.get(p["id"], 0)
        p["replies"] = replies.get(p["id"], 0)
        p["cheered"] = p["id"] in mine
    return posts


def _reply_dict(r):
    return {"id": r.id, "post_id": r.post_id, "user_id": r.user_id, "display_name": r.display_name,
            "body": r.body, "status": r.status, "created_at": r.created_at}


@app.get("/wins", response_class=HTMLResponse)
def wins_wall(request: Request):
    posts = []
    member = current_member_record(request)
    if os.environ.get("DATABASE_URL") and create_missing_tables():
        db = SessionLocal()
        try:
            posts = [_post_dict(p) for p in db.query(WinPost).filter(WinPost.status == wins.APPROVED)
                     .order_by(WinPost.id.desc()).limit(50).all()]
            _add_counts(db, posts, member[0] if member else None)
        except Exception as exc:
            print(f"Wins wall could not reach the database: {db_error_summary(exc)}")
        finally:
            db.close()
    return pages.wins_page(posts, signed_in=member is not None)


@app.get("/wins/new", response_class=HTMLResponse)
def win_form(request: Request):
    if not current_member(request):
        return RedirectResponse("/signin", status_code=303)
    return pages.win_form_page()


@app.post("/wins", response_class=HTMLResponse)
def win_submit(
    request: Request,
    post_type: str = Form(""),
    title: str = Form(""),
    body: str = Form(""),
    display_name: str = Form(""),
    level: str = Form(""),
):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    values = {"post_type": post_type, "title": title, "body": body,
              "display_name": display_name, "level": level}
    post, error = wins.clean_post(post_type, title, body, display_name, level)
    if error:
        return HTMLResponse(pages.win_form_page(error, values), status_code=400)

    db = SessionLocal()
    try:
        at = auth.now()
        recent = [p.created_at for p in db.query(WinPost).filter(WinPost.user_id == member[0]).all()]
        if wins.too_many_today(recent, at):
            return HTMLResponse(pages.win_form_page(
                "You've shared 3 posts today. Please come back tomorrow to share more.", values), status_code=429)
        db.add(WinPost(user_id=member[0], status=wins.PENDING, created_at=at, **post))
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Win post could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return pages.win_sent_page()


@app.post("/wins/{post_id}/delete")
def win_delete(post_id: int, request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        # Members can delete only their own posts; the cheers and replies go with it.
        deleted = db.query(WinPost).filter(WinPost.id == post_id, WinPost.user_id == member[0]).delete()
        if deleted:
            db.query(WinCheer).filter(WinCheer.post_id == post_id).delete()
            db.query(WinReply).filter(WinReply.post_id == post_id).delete()
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Win delete could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/account", status_code=303)


def _owner_or_404(request):
    if not is_site_owner(current_member(request)):
        raise HTTPException(status_code=404)


# ---- Owner stats -------------------------------------------------------------
# Plain daily counts, like assessments finished. No answers, addresses or
# anything else about who did it. Only the owner can see the stats page.

def count_event(name):
    """Add one to today's count. Never stops the page if it fails."""
    if name not in site_stats.COUNTED or not os.environ.get("DATABASE_URL") or not create_missing_tables():
        return
    day = site_stats.today_pacific().isoformat()
    db = SessionLocal()
    try:
        for _ in range(2):
            updated = (db.query(DailyCount).filter(DailyCount.day == day, DailyCount.name == name)
                       .update({DailyCount.count: DailyCount.count + 1}, synchronize_session=False))
            if updated:
                db.commit()
                return
            try:
                db.add(DailyCount(day=day, name=name, count=1))
                db.commit()
                return
            except Exception:
                db.rollback()   # another visitor added today's row first; try the update again
    except Exception as exc:
        db.rollback()
        print(f"Daily count could not reach the database: {db_error_summary(exc)}")
    finally:
        db.close()


@app.middleware("http")
async def count_page_visits(request: Request, call_next):
    """Count each person's page visit as one number for the day. Nothing
    about the visitor (address, browser, where they came from) is stored."""
    response = await call_next(request)
    try:
        if site_stats.is_counted_visit(request.method, request.url.path, response.status_code,
                                       response.headers.get("content-type", ""),
                                       request.headers.get("user-agent", "")):
            outside = site_stats.came_from_outside(request.headers.get("referer", ""))
            today = site_stats.today_pacific().isoformat()
            new_visitor = site_stats.is_new_visitor_today(
                request.cookies.get(site_stats.VISIT_COOKIE, ""), today)
            await run_in_threadpool(_count_visit, outside, new_visitor)
            if new_visitor:
                # Holds only today's date, so it can't identify anyone.
                response.set_cookie(site_stats.VISIT_COOKIE, today, max_age=2 * 86400,
                                    httponly=True, secure=True, samesite="lax", path="/")
    except Exception as exc:  # counting must never break a page
        print(f"Visit count skipped: {type(exc).__name__}")
    return response


def _count_visit(outside, new_visitor=False):
    if new_visitor:
        count_event("visitor")
    count_event("page_view")
    if outside:
        count_event("from_outside")


@app.get("/owner/stats", response_class=HTMLResponse)
def owner_stats(request: Request):
    _owner_or_404(request)
    if not create_missing_tables():
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    today = site_stats.today_pacific()
    db = SessionLocal()
    try:
        counts = {(r.day, r.name): r.count for r in db.query(DailyCount).all()}
        people = {
            "Members": db.query(User).count(),
            "Saved scores": db.query(SavedScore).count(),
            "Weekly check-ins": db.query(WeeklyCheckin).count(),
            "Savings goals": db.query(MemberGoal).count(),
            "Bills tracked": db.query(MemberBill).count(),
            "Monthly reminder signups": db.query(Subscriber).count(),
            "Wins waiting for review": db.query(WinPost).filter(WinPost.status == wins.PENDING).count(),
        }
    except Exception as exc:
        print(f"Owner stats could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return HTMLResponse(pages.owner_stats_page(
        site_stats.daily_rows(counts, today), site_stats.totals(counts, today, 7),
        site_stats.totals(counts, today, 30), site_stats.all_time(counts), people))


@app.get("/wins/review", response_class=HTMLResponse)
def win_review(request: Request):
    _owner_or_404(request)
    db = SessionLocal()
    try:
        posts = [_post_dict(p) for p in db.query(WinPost).filter(WinPost.status == wins.PENDING)
                 .order_by(WinPost.id).all()]
        replies = []
        for r in db.query(WinReply).filter(WinReply.status == wins.PENDING).order_by(WinReply.id).all():
            item = _reply_dict(r)
            parent = db.query(WinPost).filter(WinPost.id == r.post_id).first()
            item["post_title"] = parent.title if parent else "a deleted post"
            replies.append(item)
    finally:
        db.close()
    return pages.win_review_page(posts, replies)


def _set_status(request, post_id, status):
    _owner_or_404(request)
    db = SessionLocal()
    try:
        post = db.query(WinPost).filter(WinPost.id == post_id).first()
        if post:
            post.status = status
            db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Win review could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/wins/review", status_code=303)


@app.post("/wins/{post_id}/approve")
def win_approve(post_id: int, request: Request):
    return _set_status(request, post_id, wins.APPROVED)


@app.post("/wins/{post_id}/decline")
def win_decline(post_id: int, request: Request):
    return _set_status(request, post_id, wins.DECLINED)


# ---- Cheers and replies ----------------------------------------------------
# Cheers show only as a count. Replies, like posts, wait for the owner's approval.

def _approved_post(db, post_id):
    return db.query(WinPost).filter(WinPost.id == post_id, WinPost.status == wins.APPROVED).first()


def _detail(request, post_id, error=None, values=None, status_code=200):
    member = current_member_record(request)
    user_id = member[0] if member else None
    if not os.environ.get("DATABASE_URL") or not create_missing_tables():
        raise HTTPException(status_code=404)
    db = SessionLocal()
    try:
        row = _approved_post(db, post_id)
        if not row:
            raise HTTPException(status_code=404)
        post = _add_counts(db, [_post_dict(row)], user_id)[0]
        # Everyone sees approved replies; members also see their own waiting ones.
        query = db.query(WinReply).filter(WinReply.post_id == post_id)
        replies = [_reply_dict(r) for r in query.order_by(WinReply.id).all()
                   if r.status == wins.APPROVED or (user_id is not None and r.user_id == user_id
                                                     and r.status == wins.PENDING)]
    except HTTPException:
        raise
    except Exception as exc:
        print(f"Win page could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return HTMLResponse(pages.win_detail_page(post, replies, signed_in=member is not None,
                                              cheered=post["cheered"], my_user_id=user_id,
                                              error=error, values=values), status_code=status_code)


@app.get("/wins/{post_id}", response_class=HTMLResponse)
def win_detail(post_id: int, request: Request):
    return _detail(request, post_id)


@app.post("/wins/{post_id}/cheer")
def win_cheer(post_id: int, request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        if _approved_post(db, post_id):
            existing = db.query(WinCheer).filter(WinCheer.post_id == post_id,
                                                 WinCheer.user_id == member[0]).first()
            # A second tap takes the cheer back.
            if existing:
                db.delete(existing)
            else:
                db.add(WinCheer(post_id=post_id, user_id=member[0]))
            db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Cheer could not reach the database: {db_error_summary(exc)}")
    finally:
        db.close()
    back = request.headers.get("referer", "")
    target = f"/wins/{post_id}" if back.endswith(f"/wins/{post_id}") else "/wins"
    return RedirectResponse(target, status_code=303)


@app.post("/wins/{post_id}/replies", response_class=HTMLResponse)
def win_reply(post_id: int, request: Request, body: str = Form(""), display_name: str = Form("")):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    values = {"body": body, "display_name": display_name}
    reply, error = wins.clean_reply(body, display_name)
    if error:
        return _detail(request, post_id, error, values, 400)
    db = SessionLocal()
    try:
        if not _approved_post(db, post_id):
            raise HTTPException(status_code=404)
        at = auth.now()
        recent = [r.created_at for r in db.query(WinReply).filter(WinReply.user_id == member[0]).all()]
        if wins.too_many_replies_today(recent, at):
            db.close()
            return _detail(request, post_id,
                           "You've sent 10 replies today. Thank you for cheering people on! Please come back tomorrow.",
                           values, 429)
        db.add(WinReply(post_id=post_id, user_id=member[0], status=wins.PENDING, created_at=at, **reply))
        db.commit()
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        print(f"Reply could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return pages.reply_sent_page(post_id)


@app.post("/wins/replies/{reply_id}/delete")
def win_reply_delete(reply_id: int, request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    post_id = None
    try:
        # Members can delete only their own replies.
        reply = db.query(WinReply).filter(WinReply.id == reply_id, WinReply.user_id == member[0]).first()
        if reply:
            post_id = reply.post_id
            db.delete(reply)
            db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Reply delete could not reach the database: {db_error_summary(exc)}")
    finally:
        db.close()
    return RedirectResponse(f"/wins/{post_id}" if post_id else "/wins", status_code=303)


def _set_reply_status(request, reply_id, status):
    _owner_or_404(request)
    db = SessionLocal()
    try:
        reply = db.query(WinReply).filter(WinReply.id == reply_id).first()
        if reply:
            reply.status = status
            db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Reply review could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/wins/review", status_code=303)


@app.post("/wins/replies/{reply_id}/approve")
def win_reply_approve(reply_id: int, request: Request):
    return _set_reply_status(request, reply_id, wins.APPROVED)


@app.post("/wins/replies/{reply_id}/decline")
def win_reply_decline(reply_id: int, request: Request):
    return _set_reply_status(request, reply_id, wins.DECLINED)


# ---- Community safety ------------------------------------------------------

@app.get("/community-rules", response_class=HTMLResponse)
def community_rules():
    return pages.community_rules_page()


@app.get("/first-aid", response_class=HTMLResponse)
def first_aid():
    return pages.first_aid_page()


# ---- 30-day action plan ----------------------------------------------------
# The plan is rebuilt from the answers each time and never stored on the
# server; the plan and its ticks live only in the visitor's browser.

@app.get("/learn", response_class=HTMLResponse)
def learn_home():
    return pages.learn_index_page()


@app.get("/learn/{slug}", response_class=HTMLResponse)
def learn_guide(slug: str):
    guide = learn_library.find(slug)
    if not guide:
        return HTMLResponse(pages.learn_missing_page(), status_code=404)
    return pages.learn_guide_page(guide)


@app.get("/sitemap.xml")
def sitemap():
    return Response(pages.sitemap_xml(mailer.SITE), media_type="application/xml")


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots():
    return pages.robots_txt(mailer.SITE)


@app.get("/protect", response_class=HTMLResponse)
def protection_checkup():
    return pages.protect_page()


@app.get("/plan", response_class=HTMLResponse)
def plan_saved():
    return pages.plan_page()


@app.post("/plan", response_class=HTMLResponse)
def plan_new(
    savings: str = Form(""),
    savings_rate: str = Form(""),
    debt_health: str = Form(""),
    budgeting: str = Form(""),
    credit_score: str = Form(""),
    investing: str = Form(""),
):
    answers = {"savings": savings, "savings_rate": savings_rate, "debt_health": debt_health,
               "budgeting": budgeting, "credit_score": credit_score, "investing": investing}
    try:
        result, days = action_plan.build_plan(answers)
    except ValueError:
        return RedirectResponse("/assessment", status_code=303)
    count_event("plan")
    return pages.plan_page(result, days)


def _report(request, model, item_id, back):
    """Any signed-in member can report a post or reply. It's hidden right
    away and goes back to the owner's review page."""
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        item = db.query(model).filter(model.id == item_id, model.status == wins.APPROVED).first()
        if item:
            item.status = wins.PENDING
            db.commit()
            print(f"A member reported {model.__tablename__} #{item_id}.")
    except Exception as exc:
        db.rollback()
        print(f"Report could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return pages.report_thanks_page(back)


@app.post("/wins/{post_id}/report", response_class=HTMLResponse)
def win_report(post_id: int, request: Request):
    return _report(request, WinPost, post_id, "/wins")


@app.post("/wins/replies/{reply_id}/report", response_class=HTMLResponse)
def win_reply_report(reply_id: int, request: Request):
    return _report(request, WinReply, reply_id, "/wins")


# ---- Weekly check-in -----------------------------------------------------
# Private to each member: only the member who saved a check-in can see it.

def _checkin_dict(c):
    return {"week_start": c.week_start, "spending": c.spending, "saved": c.saved,
            "feeling": c.feeling, "step": c.step, "note": c.note or ""}


def _checkin_summary(db, user_id):
    rows = (db.query(WeeklyCheckin).filter(WeeklyCheckin.user_id == user_id)
            .order_by(WeeklyCheckin.week_start.desc()).limit(52).all())
    this_week = str(checkins.week_start(date.today()))
    current = next((r for r in rows if r.week_start == this_week), None)
    return {
        "this_week": _checkin_dict(current) if current else None,
        "streak": checkins.streak([r.week_start for r in rows], date.today()),
        "recent": [_checkin_dict(r) for r in rows if r.week_start != this_week][:8],
    }


@app.get("/checkin", response_class=HTMLResponse)
def checkin_form(request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    week = checkins.week_start(date.today())
    values = None
    db = SessionLocal()
    try:
        existing = db.query(WeeklyCheckin).filter(WeeklyCheckin.user_id == member[0],
                                                  WeeklyCheckin.week_start == str(week)).first()
        values = _checkin_dict(existing) if existing else None
    except Exception as exc:
        print(f"Check-in page could not reach the database: {db_error_summary(exc)}")
    finally:
        db.close()
    return pages.checkin_page(values, week_label=pages._week_label(str(week)))


@app.post("/checkin", response_class=HTMLResponse)
def checkin_save(
    request: Request,
    spending: str = Form(""),
    saved: str = Form(""),
    feeling: str = Form(""),
    step: str = Form(""),
    note: str = Form(""),
):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    week = str(checkins.week_start(date.today()))
    entry, error = checkins.clean_checkin(spending, saved, feeling, step, note)
    if error:
        values = {"spending": spending, "saved": saved, "feeling": feeling, "step": step, "note": note}
        return HTMLResponse(pages.checkin_page(values, error, pages._week_label(week)), status_code=400)

    db = SessionLocal()
    try:
        # One check-in per week: saving again this week updates it.
        row = db.query(WeeklyCheckin).filter(WeeklyCheckin.user_id == member[0],
                                             WeeklyCheckin.week_start == week).first()
        if row:
            for key, value in entry.items():
                setattr(row, key, value)
        else:
            db.add(WeeklyCheckin(user_id=member[0], week_start=week, created_at=auth.now(), **entry))
        db.commit()
        weeks = [r.week_start for r in db.query(WeeklyCheckin.week_start)
                 .filter(WeeklyCheckin.user_id == member[0]).all()]
    except Exception as exc:
        db.rollback()
        print(f"Check-in could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    lines = checkins.encouragement(entry, checkins.streak(weeks, date.today()))
    return pages.checkin_done_page(entry, lines)


@app.post("/checkin/delete", response_class=HTMLResponse)
def checkin_delete_all(request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        db.query(WeeklyCheckin).filter(WeeklyCheckin.user_id == member[0]).delete()
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Check-in delete could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return pages.checkins_deleted_page()


# ---- Saved score history -------------------------------------------------
# A member chooses to save a score. The score is worked out again on the
# server from the answers, so it can't be faked, and only the total, level
# and points for each area are kept. The answers themselves are not saved.

def _my_scores(db, user_id):
    rows = (db.query(SavedScore).filter(SavedScore.user_id == user_id)
            .order_by(SavedScore.saved_on.desc()).limit(60).all())
    return [{"id": r.id, "saved_on": r.saved_on, "score": r.score, "level": r.level,
             "parts": r.parts or "{}"} for r in rows]


@app.post("/scores/save", response_class=HTMLResponse)
def score_save(
    request: Request,
    savings: str = Form(""),
    savings_rate: str = Form(""),
    debt_health: str = Form(""),
    budgeting: str = Form(""),
    credit_score: str = Form(""),
    investing: str = Form(""),
):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    answers = {"savings": savings, "savings_rate": savings_rate, "debt_health": debt_health,
               "budgeting": budgeting, "credit_score": credit_score, "investing": investing}
    try:
        result = score_answers(answers)
    except ValueError:
        return RedirectResponse("/assessment", status_code=303)

    today = str(date.today())
    db = SessionLocal()
    try:
        # One saved score a day: saving again the same day replaces it.
        row = db.query(SavedScore).filter(SavedScore.user_id == member[0],
                                          SavedScore.saved_on == today).first()
        if not row:
            row = SavedScore(user_id=member[0], saved_on=today, created_at=auth.now())
            db.add(row)
        row.score = result["score"]
        row.level = result["level"]
        row.parts = history.parts_json(result)
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Score save could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return pages.score_saved_page(result["score"], result["level"])


@app.get("/scores", response_class=HTMLResponse)
def scores_history(request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        scores = _my_scores(db, member[0])
    except Exception as exc:
        print(f"Progress page could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return pages.scores_page(scores)


@app.post("/scores/{score_id}/delete")
def score_delete(score_id: int, request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        # Members can delete only their own scores.
        db.query(SavedScore).filter(SavedScore.id == score_id, SavedScore.user_id == member[0]).delete()
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Score delete could not reach the database: {db_error_summary(exc)}")
    finally:
        db.close()
    return RedirectResponse("/scores", status_code=303)


@app.post("/scores/delete-all")
def score_delete_all(request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        db.query(SavedScore).filter(SavedScore.user_id == member[0]).delete()
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Score delete could not reach the database: {db_error_summary(exc)}")
    finally:
        db.close()
    return RedirectResponse("/scores", status_code=303)


# ---- Savings goals ---------------------------------------------------------
# Private to each member. Paths start with /my-goals so they never meet the
# older owner-only /goals routes.

def _goal_dict(g):
    return {"id": g.id, "kind": g.kind, "name": g.name, "target_cents": g.target_cents,
            "saved_cents": g.saved_cents or 0, "target_date": g.target_date or "",
            "completed_on": g.completed_on or ""}


def _my_goals(db, user_id):
    rows = db.query(MemberGoal).filter(MemberGoal.user_id == user_id).order_by(MemberGoal.id).all()
    return [_goal_dict(g) for g in rows]


def _goals_view(request, member, error=None, values=None, status_code=200):
    db = SessionLocal()
    try:
        mine = _my_goals(db, member[0])
    except Exception as exc:
        print(f"Goals page could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return HTMLResponse(pages.goals_page(mine, date.today(), error, values), status_code=status_code)


@app.get("/my-goals", response_class=HTMLResponse)
def goals_home(request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    return _goals_view(request, member)


@app.post("/my-goals", response_class=HTMLResponse)
def goal_create(
    request: Request,
    kind: str = Form(""),
    name: str = Form(""),
    target: str = Form(""),
    target_date: str = Form(""),
):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    values = {"kind": kind, "name": name, "target": target, "target_date": target_date}
    goal, error = member_goals.clean_goal(kind, name, target, target_date, date.today())
    if error:
        return _goals_view(request, member, error, values, 400)
    db = SessionLocal()
    try:
        active = db.query(MemberGoal).filter(MemberGoal.user_id == member[0],
                                             MemberGoal.completed_on == "").count()
        if active >= member_goals.MAX_ACTIVE:
            db.close()
            return _goals_view(request, member, "Please finish or delete a goal before adding another.", values, 400)
        db.add(MemberGoal(user_id=member[0], saved_cents=0, completed_on="", created_at=auth.now(), **goal))
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Goal create could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/my-goals", status_code=303)


@app.post("/my-goals/{goal_id}/add", response_class=HTMLResponse)
def goal_add(goal_id: int, request: Request, amount: str = Form("")):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    cents, error = member_goals.clean_amount(amount)
    if error:
        return _goals_view(request, member, error, None, 400)
    db = SessionLocal()
    reached = None
    try:
        goal = db.query(MemberGoal).filter(MemberGoal.id == goal_id, MemberGoal.user_id == member[0]).first()
        if not goal:
            raise HTTPException(status_code=404)
        goal.saved_cents = max(0, (goal.saved_cents or 0) + cents)
        db.add(GoalEntry(goal_id=goal.id, user_id=member[0], amount_cents=cents,
                         logged_on=str(date.today()), created_at=auth.now()))
        if goal.saved_cents >= goal.target_cents and not goal.completed_on:
            goal.completed_on = str(date.today())
            reached = _goal_dict(goal)
        db.commit()
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        print(f"Goal update could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    if reached:
        return pages.goal_reached_page(reached)
    return RedirectResponse("/my-goals", status_code=303)


@app.post("/my-goals/{goal_id}/delete")
def goal_delete(goal_id: int, request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        # Members can delete only their own goals; the logged amounts go with them.
        deleted = db.query(MemberGoal).filter(MemberGoal.id == goal_id,
                                              MemberGoal.user_id == member[0]).delete()
        if deleted:
            db.query(GoalEntry).filter(GoalEntry.goal_id == goal_id, GoalEntry.user_id == member[0]).delete()
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Goal delete could not reach the database: {db_error_summary(exc)}")
    finally:
        db.close()
    return RedirectResponse("/my-goals", status_code=303)


# ---- Budget builder (public calculator; nothing is saved) ------------------

# ---- Bill due-date tracker -------------------------------------------------
# Private to each member. Bills never hold account numbers.

def _bill_dict(b):
    return {"id": b.id, "name": b.name, "amount_cents": b.amount_cents or 0, "due_day": b.due_day,
            "autopay": b.autopay or 0, "paid_month": b.paid_month or ""}


def _my_bills(db, user_id):
    rows = db.query(MemberBill).filter(MemberBill.user_id == user_id).order_by(MemberBill.id).all()
    return [_bill_dict(b) for b in rows]


def _bills_view(member, error=None, values=None, status_code=200):
    db = SessionLocal()
    try:
        mine = _my_bills(db, member[0])
        reminder_box = _reminder_box(db, member)
    except Exception as exc:
        print(f"Bills page could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return HTMLResponse(pages.bills_page(mine, date.today(), error, values, reminder_box),
                        status_code=status_code)


@app.get("/my-bills", response_class=HTMLResponse)
def bills_home(request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    return _bills_view(member)


@app.post("/my-bills", response_class=HTMLResponse)
def bill_create(
    request: Request,
    name: str = Form(""),
    amount: str = Form(""),
    due_day: str = Form(""),
    autopay: str = Form(""),
):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    values = {"name": name, "amount": amount, "due_day": due_day, "autopay": autopay}
    bill, error = member_bills.clean_bill(name, amount, due_day, autopay == "1")
    if error:
        return _bills_view(member, error, values, 400)
    db = SessionLocal()
    try:
        count = db.query(MemberBill).filter(MemberBill.user_id == member[0]).count()
        if count >= member_bills.MAX_BILLS:
            db.close()
            return _bills_view(member, "Please delete a bill before adding another.", values, 400)
        db.add(MemberBill(user_id=member[0], paid_month="", created_at=auth.now(), **bill))
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Bill create could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/my-bills", status_code=303)


@app.post("/my-bills/{bill_id}/paid")
def bill_paid(bill_id: int, request: Request, paid: str = Form("1")):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        bill = db.query(MemberBill).filter(MemberBill.id == bill_id, MemberBill.user_id == member[0]).first()
        if not bill:
            raise HTTPException(status_code=404)
        bill.paid_month = member_bills.month_key(date.today()) if paid == "1" else ""
        db.commit()
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        print(f"Bill update could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/my-bills", status_code=303)


@app.post("/my-bills/{bill_id}/delete")
def bill_delete(bill_id: int, request: Request):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    db = SessionLocal()
    try:
        # Members can delete only their own bills.
        deleted = db.query(MemberBill).filter(MemberBill.id == bill_id, MemberBill.user_id == member[0]).delete()
        if deleted:
            db.query(BillReminderSent).filter(BillReminderSent.bill_id == bill_id).delete()
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Bill delete could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/my-bills", status_code=303)


# ---- Earned100 Plus: bill reminder emails ----------------------------------
# Hidden until PLUS_MODE is "test" or "on". Plus members choose to get an
# email a few days before each unpaid bill is due. Logs never hold
# addresses or bill names.

def _plan_dict(row):
    return {"status": row.status, "ends_at": row.ends_at or 0} if row else None


def member_has_plus(db, member):
    if plus.mode() == plus.OFF:
        return False
    row = db.query(MemberPlan).filter(MemberPlan.user_id == member[0]).first()
    return plus.has_plus(_plan_dict(row), auth.now(), is_owner=is_site_owner(member[1]))


def _reminder_box(db, member):
    """What the bills page shows about reminders, or None to show nothing."""
    if plus.mode() == plus.OFF:
        return None
    if not member_has_plus(db, member):
        return {"plus": False} if plus.show_plus_note() else None
    setting = db.query(BillReminderSetting).filter(BillReminderSetting.user_id == member[0]).first()
    return {"plus": True, "enabled": bool(setting and setting.enabled),
            "days": setting.days_before if setting else bill_reminders.DEFAULT_DAYS}


@app.post("/my-bills/reminders")
def bill_reminder_setting(request: Request, enabled: str = Form(""), days: str = Form("")):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    if plus.mode() == plus.OFF:
        raise HTTPException(status_code=404)
    db = SessionLocal()
    try:
        if not member_has_plus(db, member):
            return RedirectResponse("/my-bills", status_code=303)
        setting = db.query(BillReminderSetting).filter(BillReminderSetting.user_id == member[0]).first()
        if not setting:
            setting = BillReminderSetting(user_id=member[0], enabled=0,
                                          days_before=bill_reminders.DEFAULT_DAYS, updated_at=auth.now())
            db.add(setting)
        setting.enabled = 1 if enabled == "1" else 0
        setting.days_before = bill_reminders.clean_days(days)
        setting.updated_at = auth.now()
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Bill reminder setting could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/my-bills", status_code=303)


@app.post("/bills/reminders/send", dependencies=ADMIN_ONLY)
def bill_reminders_send(confirm: str = ""):
    """Send today's bill reminder emails (owner's key; run daily by a
    GitHub workflow). Without ?confirm=yes it only reports counts."""
    if plus.mode() == plus.OFF:
        return {"skipped": "Plus is off"}
    if not create_missing_tables():
        return {"error": "database not set up"}
    today = date.today()
    now = auth.now()
    db = SessionLocal()
    planned = []
    try:
        settings = db.query(BillReminderSetting).filter(BillReminderSetting.enabled == 1).all()
        for setting in settings:
            user = db.query(User).filter(User.id == setting.user_id).first()
            if not user or not user.email or not member_has_plus(db, (user.id, user.email)):
                continue
            mine = _my_bills(db, user.id)
            if not mine:
                continue
            ids = [b["id"] for b in mine]
            sent = {(r.bill_id, r.due_date) for r in
                    db.query(BillReminderSent).filter(BillReminderSent.bill_id.in_(ids)).all()}
            pairs = bill_reminders.bills_to_remind(mine, today, setting.days_before, sent)
            if pairs:
                planned.append((user.email, pairs))
    except Exception as exc:
        print(f"Bill reminders could not reach the database: {db_error_summary(exc)}")
        db.close()
        return {"error": "database unavailable"}

    if confirm != "yes":
        db.close()
        return {"would_email": min(len(planned), mailer.MAX_PER_RUN),
                "bills": sum(len(p) for _, p in planned)}

    api_key = os.environ.get("RESEND_API_KEY", "")
    if not api_key:
        db.close()
        return {"error": "RESEND_API_KEY is not set"}

    sent_count = failed = 0
    try:
        for email, pairs in planned[:mailer.MAX_PER_RUN]:
            if mailer.send_via_resend(email, bill_reminders.build_email(pairs, today), api_key):
                sent_count += 1
                for bill, due in pairs:
                    db.add(BillReminderSent(bill_id=bill["id"], due_date=due.isoformat(), sent_at=now))
                db.commit()
            else:
                failed += 1
            time.sleep(mailer.PAUSE_SECONDS)
    except Exception as exc:
        db.rollback()
        print(f"Bill reminders stopped early: {db_error_summary(exc)}")
    finally:
        db.close()
    result = {"emailed": sent_count, "failed": failed,
              "not_sent_over_limit": max(0, len(planned) - mailer.MAX_PER_RUN)}
    print(f"Bill reminders: {result}")
    return result


# ---- Earned100 Plus: monthly progress report -------------------------------
# Built only from what the member already saved. Hidden while Plus is off.

def _report_for(db, user_id, year, month):
    scores = _my_scores(db, user_id)
    weeks = [{"week_start": r.week_start, "saved": r.saved} for r in
             db.query(WeeklyCheckin).filter(WeeklyCheckin.user_id == user_id).all()]
    goals_list = _my_goals(db, user_id)
    entries = [{"amount_cents": e.amount_cents, "logged_on": e.logged_on} for e in
               db.query(GoalEntry).filter(GoalEntry.user_id == user_id).all()]
    return monthly_report.build_report(year, month, scores, weeks, goals_list, entries,
                                       _my_bills(db, user_id))


@app.get("/my-report", response_class=HTMLResponse)
def report_home(request: Request, month: str = ""):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    if plus.mode() == plus.OFF:
        raise HTTPException(status_code=404)
    today = date.today()
    db = SessionLocal()
    try:
        if not member_has_plus(db, member):
            return HTMLResponse(pages.report_locked_page(plus.show_plus_note()))
        year, mon = monthly_report.parse_month(month, today)
        rep = _report_for(db, member[0], year, mon)
        setting = db.query(ReportEmailSetting).filter(ReportEmailSetting.user_id == member[0]).first()
    except Exception as exc:
        print(f"Report page could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return HTMLResponse(pages.report_page(rep, monthly_report.recent_months(today),
                                          bool(setting and setting.enabled)))


@app.post("/my-report/email")
def report_email_setting(request: Request, enabled: str = Form("")):
    member = current_member_record(request)
    if not member:
        return RedirectResponse("/signin", status_code=303)
    if plus.mode() == plus.OFF:
        raise HTTPException(status_code=404)
    db = SessionLocal()
    try:
        if not member_has_plus(db, member):
            return RedirectResponse("/my-report", status_code=303)
        setting = db.query(ReportEmailSetting).filter(ReportEmailSetting.user_id == member[0]).first()
        if not setting:
            setting = ReportEmailSetting(user_id=member[0], enabled=0, last_sent_month="",
                                         updated_at=auth.now())
            db.add(setting)
        setting.enabled = 1 if enabled == "1" else 0
        setting.updated_at = auth.now()
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Report email setting could not reach the database: {db_error_summary(exc)}")
        return HTMLResponse(pages.reminder_error_page(), status_code=503)
    finally:
        db.close()
    return RedirectResponse("/my-report", status_code=303)


@app.post("/report/send", dependencies=ADMIN_ONLY)
def report_send(confirm: str = ""):
    """Email last month's report to Plus members who asked for it (owner's
    key; run on the 1st by a GitHub workflow). Without ?confirm=yes it only
    reports counts. Each month's report goes to a member once."""
    if plus.mode() == plus.OFF:
        return {"skipped": "Plus is off"}
    if not create_missing_tables():
        return {"error": "database not set up"}
    year, mon = monthly_report.previous_month(date.today())
    key = monthly_report.month_key(year, mon)
    db = SessionLocal()
    planned = []
    try:
        for setting in db.query(ReportEmailSetting).filter(ReportEmailSetting.enabled == 1).all():
            if setting.last_sent_month == key:
                continue
            user = db.query(User).filter(User.id == setting.user_id).first()
            if not user or not user.email or not member_has_plus(db, (user.id, user.email)):
                continue
            planned.append((setting.id, user.email, _report_for(db, user.id, year, mon)))
    except Exception as exc:
        print(f"Monthly reports could not reach the database: {db_error_summary(exc)}")
        db.close()
        return {"error": "database unavailable"}

    if confirm != "yes":
        db.close()
        return {"would_email": min(len(planned), mailer.MAX_PER_RUN), "month": key}

    api_key = os.environ.get("RESEND_API_KEY", "")
    if not api_key:
        db.close()
        return {"error": "RESEND_API_KEY is not set"}

    sent_count = failed = 0
    try:
        for setting_id, email, rep in planned[:mailer.MAX_PER_RUN]:
            if mailer.send_via_resend(email, monthly_report.build_email(rep), api_key):
                sent_count += 1
                row = db.query(ReportEmailSetting).filter(ReportEmailSetting.id == setting_id).first()
                if row:
                    row.last_sent_month = key
                    db.commit()
            else:
                failed += 1
            time.sleep(mailer.PAUSE_SECONDS)
    except Exception as exc:
        db.rollback()
        print(f"Monthly reports stopped early: {db_error_summary(exc)}")
    finally:
        db.close()
    result = {"emailed": sent_count, "failed": failed, "month": key,
              "not_sent_over_limit": max(0, len(planned) - mailer.MAX_PER_RUN)}
    print(f"Monthly reports: {result}")
    return result


@app.get("/calculators/budget", response_class=HTMLResponse)
def budget_form():
    return pages.budget_page()


@app.post("/calculators/budget", response_class=HTMLResponse)
async def budget_result(request: Request):
    form = await request.form()
    values = {k: str(form.get(k, ""))[:20] for k in ("take_home", "needs", "wants", "savings")}
    try:
        pay = calc.parse_money(values["take_home"], "your monthly take-home pay", allow_zero=False)
        needs = calc.parse_money(values["needs"], "your needs") if values["needs"].strip() else None
        wants = calc.parse_money(values["wants"], "your wants") if values["wants"].strip() else None
        savings = calc.parse_money(values["savings"], "your savings") if values["savings"].strip() else None
        if (needs is None) != (wants is None):
            raise ValueError("To compare, please enter both needs and wants, or leave both blank.")
    except ValueError as exc:
        return HTMLResponse(pages.budget_page(values, error=str(exc)), status_code=400)
    return pages.budget_page(values, calc.budget_plan(pay, needs, wants, savings))


# ---- Shareable score card ---------------------------------------------------
# Public. The link holds only a score number; nothing about the person.

OG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "static", "og")


@app.get("/card", response_class=HTMLResponse)
def score_card(score: str = ""):
    value = share.clean_score(score)
    if value is None:
        return RedirectResponse("/assessment", status_code=303)
    count_event("card_view")
    return pages.card_page(share.card(value))


@app.get("/og/{name}.png")
def og_image(name: str):
    if name not in {n.lower() for n in share.LEVEL_NAMES}:
        raise HTTPException(status_code=404)
    with open(os.path.join(OG_DIR, f"{name}.png"), "rb") as fh:
        data = fh.read()
    return Response(data, media_type="image/png", headers={"Cache-Control": "public, max-age=86400"})


# ---- Logo for the browser tab ----------------------------------------------

@app.get("/favicon.svg")
def favicon_svg():
    return Response(pages.FAVICON_SVG, media_type="image/svg+xml",
                    headers={"Cache-Control": "public, max-age=86400"})


@app.get("/favicon.ico")
def favicon_ico():
    return RedirectResponse("/favicon.svg", status_code=301)
