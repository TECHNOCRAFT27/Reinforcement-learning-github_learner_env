from github_learner_env_environment import GitHubLearnerEnv
from models import Action
import random

env = GitHubLearnerEnv()
obs = env.reset()

done = False

available = [
    r for r in env.repos
    if r.skill not in env.state.mastered_skills
]

if not available:
    available = env.repos  # fallback



while not done:
    action = Action(repo_id=random.choice([r.id for r in available]))   
    # ✅ FIX HERE
    obs, reward, done = env.step(action)

    print("Step:", obs.current_state.step_count)
    print("Skills:", obs.current_state.mastered_skills)
    print("------")

print("FINAL SCORE:", env.state.progress_score)

result = env.evaluate()

print("EVALUATION:")
for k, v in result.items():
    print(f"{k}: {v:.2f}")
