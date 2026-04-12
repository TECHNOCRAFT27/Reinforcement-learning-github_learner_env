from server.github_learner_env_environment import GitHubLearnerEnv
from models import Action
import random


env = GitHubLearnerEnv()
obs = env.reset()

total_reward = 0

while not obs.done:
    repo = random.choice(obs.available_repos)
    action = Action(repo_id=repo.id)

    obs = env.step(action)
    total_reward += obs.reward

print("Final State:", env.state)
print("Total Reward:", total_reward)

for t in env.get_tasks():
    print(t["id"], t["grader"](env))
