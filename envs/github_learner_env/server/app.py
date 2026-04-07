# server/app.py

from openenv.core.env_server.http_server import create_app
from models import State, Observation, Action




# =========================
# CREATE APP (Fixed for Hackathon)
# =========================
app = create_app(
    env_name="github_learner_env", # env name string, required
    action_model=Action,           # action model
    obs_model=Observation,         # observation model
    state_model=State              # state model
)

# =========================
# RUN SERVER
# =========================
def main():
    import uvicorn

    # Use 'server.app:app' so Hugging Face Spaces can find your FastAPI/Starlette app
    uvicorn.run(
        "server.app:app",  # points to the app object above
        host="0.0.0.0",
        port=8000,
        reload=False,      # no reload in Spaces
        log_level="info"
    )


if __name__ == "__main__":
    main()
