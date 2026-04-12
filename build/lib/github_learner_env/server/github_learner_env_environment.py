import json
import random
import uuid
from pathlib import Path

from models import State, Observation, Action, RepoInfo


# =========================
# 🔥 CLAMP FUNCTION
# =========================
def clamp(x):
    return max(0.01, min(float(x), 0.99))


class GitHubLearnerEnv:
    def __init__(self):
        json_path = Path(__file__).parent / "repos.json"

        if not json_path.exists():
            raise FileNotFoundError("repos.json missing")

        with open(json_path, "r") as f:
            data = json.load(f)

        self.repos = [RepoInfo(**r) for r in data]
        print(f"✅ Loaded {len(self.repos)} repos")

        self.state = State()

    # =========================
    # RESET
    # =========================
    def reset(self, seed=None):
        if seed is not None:
            random.seed(seed)

        self.state = State(
            episode_id=uuid.uuid4().hex,
            step_count=0,
            curriculum_level=1,
            mastered_skills=[],
            steps_taken=0,
            progress_score=0.0,
        )

        return self._obs(0.0, False)

    # =========================
    # STEP
    # =========================
    def step(self, action: Action):
        repo = self._find_repo(action.repo_id)

        if repo is None:
            raise ValueError(f"Invalid repo id: {action.repo_id}")

        self.state.step_count += 1
        self.state.steps_taken += 1

        reward = self._compute_reward(repo)

        if repo.skill not in self.state.mastered_skills:
            self.state.mastered_skills.append(repo.skill)

        self.state.progress_score += reward

        self.state.curriculum_level = min(
            5,
            1 + len(self.state.mastered_skills) // 2
        )

        done = self.state.step_count >= 5

        return self._obs(reward, done)

    # =========================
    # FIND REPO
    # =========================
    def _find_repo(self, repo_id: int):
        try:
            repo_id = int(repo_id)
        except:
            return None

        return next((r for r in self.repos if r.id == repo_id), None)

    # =========================
    # REWARD ENGINE
    # =========================
    def _compute_reward(self, repo: RepoInfo):
        skills = self.state.mastered_skills

        already = repo.skill in skills
        prereq_ok = all(p in skills for p in repo.prereqs)

        reward = 0.0
        reward += 1.8 if not already else -0.4
        reward += 1.5 if prereq_ok else -0.6
        reward += 0.2 * min(repo.difficulty, 5)
        reward -= 0.02

        return float(reward)

    # =========================
    # OBSERVATION
    # =========================
    def _obs(self, reward, done):
        level = self.state.curriculum_level

        available = [
            r for r in self.repos
            if r.difficulty <= level * 2
        ]

        return Observation(
            available_repos=available or self.repos,
            current_state=self._safe_state(),
            message=f"Level {level} 🚀 keep learning",
            reward=float(reward),
            done=done
        )

    def _safe_state(self):
        return self.state.model_copy()

    # =========================
    # 🔥 EVALUATION
    # =========================
    def evaluate(self):
        tasks = self.get_tasks()
        results = {}

        for t in tasks:
            try:
                val = float(t["grader"](self))
                val = clamp(val)
                results[t["id"]] = val
            except Exception as e:
                print(f"[EVAL ERROR] {t['id']} -> {e}")
                results[t["id"]] = 0.01

        return {
            "scores": results,
            "avg": sum(results.values()) / max(1, len(results))
        }

    # =========================
    # 🔥 TASKS (VALIDATOR SAFE)
    # =========================
    def get_tasks(self):
        return [
            {
                "id": "exploration",
                "description": "Measures how many unique skills are explored",
                "grader": lambda env: env.grade_exploration(env)
            },
            {
                "id": "dependencies",
                "description": "Checks if prerequisite dependencies are satisfied",
                "grader": lambda env: env.grade_dependencies(env)
            },
            {
                "id": "efficiency",
                "description": "Evaluates reward efficiency over steps",
                "grader": lambda env: env.grade_efficiency(env)
            }
        ]

    # 🔥 Compatibility method
    def tasks(self):
        return self.get_tasks()

    # =========================
    # 🔥 GRADERS
    # =========================
    def grade_exploration(self, env):
        score = len(self.state.mastered_skills) / max(1, len(self.repos))
        return clamp(score)

    def grade_dependencies(self, env):
        skills = self.state.mastered_skills

        if not skills:
            return 0.02

        ok = 0
        for s in skills:
            repo = next((r for r in self.repos if r.skill == s), None)
            if repo and all(p in skills for p in repo.prereqs):
                ok += 1

        score = ok / len(skills)
        return clamp(score)

    def grade_efficiency(self, env):
        score = self.state.progress_score / 12.0
        return clamp(score)

    # =========================
    # ASYNC
    # =========================
    async def reset_async(self, seed=None):
        return self.reset(seed)

    async def step_async(self, action):
        return self.step(action)

    def close(self):
        pass


# =========================
# 🔥 GLOBAL FALLBACK
# =========================
# =========================
# 🔥 GLOBAL FALLBACK (FINAL FIX)
# =========================
def get_tasks(env=None):
    if env is None:
        env = GitHubLearnerEnv()
    return env.get_tasks()


def tasks(env=None):
    return get_tasks(env)
