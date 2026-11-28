from fastapi import FastAPI

app = FastAPI(
    title="Earned100 API",
    version="0.1"
)

users = []

@app.get("/")
def home():
    return {"message": "Welcome to Earned100"}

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
