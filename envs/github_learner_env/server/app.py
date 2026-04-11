# server/app.py

from openenv.core.env_server.http_server import create_app
from server.github_learner_env_environment import GitHubLearnerEnv  # your env class

try:
    from models import State, Observation, Action, RepoInfo
except ImportError:
    from server.models import State, Observation, Action, RepoInfo

# =========================
# CREATE APP
# =========================
app = create_app(
    GitHubLearnerEnv,  # your environment class
    action_cls=Action,  # action model
    observation_cls=Observation  # observation model
)
from fastapi import FastAPI

# app is already created by create_app
@app.post("/reset")
async def reset_env():
    # optionally reset your env state here
    return {"status": "ok"}
# =========================
# RUN SERVER
# =========================
def main():
    import uvicorn

    uvicorn.run(
        "server.app:app",  # HF Space expects this format
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )


if __name__ == "__main__":
    main()
