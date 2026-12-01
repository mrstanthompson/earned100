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

app = FastAPI(
    title="Earned100 API",
    version="0.1"
)

users = []


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <head>
        <title>Earned100</title>
    </head>
    <body style="font-family: Arial; max-width: 900px; margin:auto; padding:40px;">

        <h1>Earned100™</h1>

        <h2>Build Financial Momentum</h2>

        <p>
        Discover your Earned100 Score,
        track your progress,
        and achieve your goals.
        </p>

        <p>
        <a href="/assessment">Take the Assessment</a>
        </p>

        <hr>

        <p>
        A Thompson2 Company
        </p>

    </body>
    </html>
    """

@app.get("/users")
def get_users():
    return users

@app.post("/users")
def create_user(email: str):
    user = {"email": email}
    users.append(user)
    return user

@app.get("/momentum")
def momentum():
    return {
        "score": 100,
        "level": "Builder",
        "streak": 1
    }


@app.post("/posts")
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

@app.get("/posts")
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

@app.post("/comments")
def create_comment(
    post_id: int,
    user_id: int,
    content: str
):
    return {
        "message": "Comment created"
    }

@app.get("/comments")
def get_comments():
    return []

@app.post("/posts/{post_id}/like")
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

@app.put("/posts/{post_id}")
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


@app.put("/posts/{post_id}/type")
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


@app.post("/assessment/answer")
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

@app.get("/assessment/answers")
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


@app.get("/healthscore/{user_id}")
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
        level = "Financially Vulnerable"
        next_step = "Build emergency savings"

    elif total_score < 500:
        level = "Builder"
        next_step = "Increase savings rate"

    elif total_score < 750:
        level = "Momentum"
        next_step = "Accelerate wealth building"

    else:
        level = "Wealth Builder"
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

@app.post("/assessment/complete/{user_id}")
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
        level = "Financially Vulnerable"

    elif total_score < 500:
        level = "Builder"

    elif total_score < 750:
        level = "Momentum"

    else:
        level = "Wealth Builder"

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


@app.get("/healthscore/history/{user_id}")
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

@app.get("/dashboard/{user_id}", response_class=HTMLResponse)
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


@app.post("/goals")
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



@app.get("/goals/{user_id}")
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

@app.put("/goals/{goal_id}")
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

    return """
    <html>
    <head>
        <title>Earned100 Assessment</title>

        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 900px;
                margin: auto;
                padding: 40px;
            }

            h1 {
                color: #1f4e79;
            }

            .question {
                margin-bottom: 30px;
            }
        </style>
    </head>

    <body>

        <h1>Earned100 Assessment</h1>

        <p>
        Complete the assessment to calculate your Earned100 Score.
        </p>

        <form action="/results" method="post">

            <div class="question">
                <h3>1. Emergency Savings</h3>

                <select name="savings">
                    <option>Less than 1 Month</option>
                    <option>1 Month</option>
                    <option>3 Months</option>
                    <option>6+ Months</option>
                </select>
            </div>

            <div class="question">
                <h3>2. Monthly Savings Rate</h3>

                <select name="savings_rate">
                    <option>0-5%</option>
                    <option>6-10%</option>
                    <option>11-20%</option>
                    <option>20%+</option>
                </select>
            </div>

            <div class="question">

                <h3>3. Debt Health</h3>

                <select name="debt_health">
                    <option>High-interest debt growing</option>
                    <option>Making minimum payments</option>
                    <option>Actively reducing debt</option>
                    <option>Debt free</option>
                </select>
           </div>

           <div class="question">
                <h3>4. Budgeting Habits</h3>

                <select name="budgeting">
                    <option>Never</option>
                    <option>Sometimes</option>
                    <option>Usually</option>
                    <option>Always</option>
                </select>
           </div>

           <div class="question">
               <h3>5. Credit Health</h3>

               <select name="credit_score">
                   <option>Below 580</option>
                   <option>580-669</option>
                   <option>670-739</option>
                   <option>740-799</option>
                   <option>800+</option>
               </select>

           </div>

           <div class="question">
               <h3>6. Investing Habits</h3>

               <select name="investing">
                   <option>Not investing</option>
                   <option>Occasional contributions</option>
                   <option>Monthly contributions</option>
                   <option>Automated investing</option>
               </select>
           </div>

            <button type="submit">
                Calculate My Score
            </button>

        </form>

    </body>
    </html>
    """

@app.post("/results", response_class=HTMLResponse)
def results(
    savings: str = Form(...),
    savings_rate: str = Form(...),
    debt_health: str = Form(...),
    budgeting: str = Form(...),
    credit_score: str = Form(...),
    investing: str = Form(...)
):

    score = 0

    score += calculate_points(1, savings)
    score += calculate_points(2, savings_rate)
    score += calculate_points(3, debt_health)
    score += calculate_points(4, budgeting)
    score += calculate_points(5, credit_score)
    score += calculate_points(6, investing)

    if score < 250:
        level = "Financially Vulnerable"

    elif score < 500:
        level = "Builder"

    elif score < 750:
        level = "Momentum"

    else:
        level = "Wealth Builder"

    if score < 250:
        recommendation = "Build emergency savings."

    elif score < 500:
        recommendation = "Increase your savings rate."

    elif score < 750:
        recommendation = "Accelerate wealth building."

    else:
        recommendation = "Focus on wealth preservation."


    return f"""
    <html>
    <body style="font-family: Arial, sans-serif;max-width: 900px;margin: auto;padding: 40px;background: #f8f9fa;">
        <h1>Your Earned100 Score</h1>

        <div style="
        background:white;
        padding:30px;
        border-radius:12px;
        box-shadow:0 2px 10px rgba(0,0,0,.1);
        ">

        <h2 style="
        font-size:72px;
        color:#1f4e79;
        margin:0;
        ">
        {score}
        </h2>

        <h3 style="
        background:#eef5ff;
        padding:10px;
        border-radius:8px;
        display:inline-block;
        ">
        {level}
        </h3>

        <p>
        {recommendation}
        </p>

        <a href="/dashboard/1">
        View Dashboard
        </a>

        </div>

    </body>
    </html>
    """
