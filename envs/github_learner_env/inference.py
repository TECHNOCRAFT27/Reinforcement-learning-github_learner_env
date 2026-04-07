import os
import re
import random
from typing import List, Optional
from openai import OpenAI

from server.github_learner_env_environment import GitHubLearnerEnv
from models import Action

# =========================
# ENV CONFIG
# =========================

API_KEY = os.getenv("HF_TOKEN") or os.getenv("API_KEY")
API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")

USE_LLM = API_KEY is not None and API_KEY != ""

TASK_NAME = "github_skill_path"
BENCHMARK = "github_learner_env"

MAX_STEPS = 5

random.seed(42)

# =========================
# LOGGING
# =========================

def log_start(task: str, env: str, model: str):
    print(f"[START] task={task} env={env} model={model}", flush=True)


def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str]):
    error_val = error if error else "null"
    print(
        f"[STEP] step={step} action={action} reward={reward:.2f} done={str(done).lower()} error={error_val}",
        flush=True,
    )


def log_end(success: bool, steps: int, score: float, rewards: List[float]):
    rewards_str = ",".join(f"{r:.2f}" for r in rewards)
    print(
        f"[END] success={str(success).lower()} steps={steps} score={score:.2f} rewards={rewards_str}",
        flush=True,
    )

# =========================
# ACTION SELECTION
# =========================

def choose_action(client, obs):
    state = obs.current_state
    repos = obs.available_repos

    if not repos:
        return None

    if USE_LLM and client is not None:
        prompt = f"""
Pick best repo id.

Skills: {state.mastered_skills}
Repos: {[(r.id, r.skill, r.prereqs, r.difficulty) for r in repos]}

Return ONLY integer.
"""
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=10
            )

            content = response.choices[0].message.content
            match = re.search(r"\d+", content)

            if match:
                return int(match.group())

        except Exception as e:
            print(f"[DEBUG] LLM error: {e}")

    # fallback
    valid = [
        r for r in repos
        if r.skill not in state.mastered_skills
        and all(pr in state.mastered_skills for pr in r.prereqs)
    ]

    if not valid:
        valid = repos

    best = max(valid, key=lambda r: r.difficulty)
    return best.id


# =========================
# MAIN LOOP
# =========================

def main():
    client = None

    if USE_LLM:
        try:
            client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
        except:
            client = None

    env = GitHubLearnerEnv()

    rewards = []
    steps_taken = 0
    success = False
    score = 0.0

    log_start(TASK_NAME, BENCHMARK, MODEL_NAME)

    try:
        obs = env.reset()
        done = obs.done

        for step in range(1, MAX_STEPS + 1):
            if done:
                break

            action_id = choose_action(client, obs)
            action = Action(repo_id=action_id)

            try:
                obs = env.step(action)
                reward = obs.reward
                done = obs.done
                error = None
            except Exception as e:
                reward = 0.0
                done = True
                error = str(e)

            rewards.append(reward)
            steps_taken = step

            repo = next((r for r in env.repos if r.id == action_id), None)
            skill = repo.skill if repo else "unknown"

            log_step(
                step,
                f"{action_id}:{skill}",
                reward,
                done,
                error
            )

        total_reward = sum(rewards)
        max_possible = 15.0

        score = total_reward / max_possible if max_possible > 0 else 0.0
        score = max(0.0, min(score, 1.0))

        success = score > 0.3

    finally:
        env.close()
        log_end(success, steps_taken, score, rewards)


if __name__ == "__main__":
    main()
