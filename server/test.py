# server/test.py
import sys
import os

# 1️⃣ Add env root to sys.path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

# 2️⃣ Now absolute imports work
from models import Action
from server.github_learner_env_environment import GitHubLearnerEnv

if __name__ == "__main__":
    env = GitHubLearnerEnv()

    # RESET
    obs = env.reset()
    print("RESET OBS:", obs)

    # STEP 1
    action = Action(repo_id=1)
    obs = env.step(action)
    print("STEP 1 OBS:", obs)

    # STEP 2
    action = Action(repo_id=2)
    obs = env.step(action)
    print("STEP 2 OBS:", obs)

    # EVALUATE
    scores = env.evaluate()
    print("EVALUATE SCORES:", scores)
