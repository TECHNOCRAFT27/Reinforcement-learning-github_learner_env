import matplotlib.pyplot as plt
from server.github_learner_env_environment import GitHubLearnerEnv
from models import Action
import random


env = GitHubLearnerEnv()
obs = env.reset()

rewards = []
skills = []

while not obs.done:
    repo = random.choice(obs.available_repos)
    action = Action(repo_id=repo.id)

    obs = env.step(action)

    rewards.append(obs.reward)
    skills.append(len(env.state.mastered_skills))


plt.plot(rewards, label="Reward")
plt.plot(skills, label="Skills")

plt.xlabel("Steps")
plt.ylabel("Value")
plt.title("Learning Progress")
plt.legend()

plt.show()
