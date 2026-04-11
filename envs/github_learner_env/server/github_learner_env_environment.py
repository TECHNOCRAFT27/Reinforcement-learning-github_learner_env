import json, random, uuid
from pathlib import Path
from typing import Optional

try:
    from models import State, Observation, Action, RepoInfo
except ImportError:
    from server.models import State, Observation, Action, RepoInfo


class GitHubLearnerEnv:
    def __init__(self):
        json_path = Path(__file__).parent / "repos.json"
        if not json_path.exists():
            raise FileNotFoundError(f"repos.json not found at {json_path}")

        with open(json_path, "r") as f:
            data = json.load(f)

        self.repos = [RepoInfo(**repo) for repo in data]
        print(f"✅ {len(self.repos)} repos loaded!")

        self.state = State(step_count=0, mastered_skills=[])

    # ---------------- RESET ----------------
    def reset(self, seed=None):
        if seed:
            random.seed(seed)

        self.state = State(
            episode_id=uuid.uuid4().hex,
            step_count=0,
            mastered_skills=[],
            steps_taken=0,
            progress_score=0.0
        )
        return self._get_observation(reward=0.0, done=False)

    # ---------------- STEP ----------------
    def step(self, action: Action):
        repo = self._find_repo(action.repo_id)
        if not repo:
            raise ValueError(f"Repo {action.repo_id} not found")

        self.state.step_count += 1
        self.state.steps_taken += 1

        reward = self._compute_reward(repo)
        self.state.mastered_skills.add(repo.skill)
        self.state.progress_score += reward

        done = self.state.step_count >= 5
        return self._get_observation(reward=reward, done=done)

    # ---------------- HELPERS ----------------
    def _find_repo(self, repo_id: int) -> Optional[RepoInfo]:
        for r in self.repos:
            if r.id == repo_id:
                return r
        return None

    def _compute_reward(self, repo: RepoInfo) -> float:
        reward = 0.0

        already_learned = repo.skill in self.state.mastered_skills
        prereqs_met = all(pr in self.state.mastered_skills for pr in repo.prereqs)

        # ❌ Duplicate penalty
        if already_learned:
            reward -= 1.5
        else:
            reward += 3.0  # new skill reward

        # 📚 Dependency logic
        if prereqs_met:
            reward += 2.0
        else:
            reward -= 2.0

        # ⚡ Efficiency penalty
        reward -= 0.1 * self.state.step_count

        return reward
    def _get_observation(self, reward=0.0, done=False) -> Observation:
        return Observation(
            available_repos=self.repos,
            current_state=self.state,
            message="Keep learning 🚀",
            reward=reward,
            done=done
        )

    # ---------------- ASYNC ----------------
    async def reset_async(self, seed=None):
        return self.reset(seed)

    async def step_async(self, action):
        return self.step(action)

    # ---------------- CLEANUP ----------------
    def close(self):
        pass

    # ---------------- CLAMP ----------------
    def _clamp_score(self, score: float) -> float:
        """Ensure score is strictly between 0 and 1 for validator."""
        return max(0.01, min(0.99, score))

    # ---------------- GRADERS ----------------
    def grade_task_exploration(self) -> float:
        """Score based on unique skills mastered"""
        unique_skills = len(set(self.state.mastered_skills))
        score = unique_skills / max(len(self.repos), 1)
        return self._clamp_score(score)

    def grade_task_dependencies(self) -> float:
        """Score based on correct dependency completion"""
        total = len(self.state.mastered_skills)
        if total == 0:
            return 0.01
        correct = 0
        for skill in self.state.mastered_skills:
            repo = next(r for r in self.repos if r.skill == skill)
            if all(pr in self.state.mastered_skills for pr in repo.prereqs):
                correct += 1
        score = correct / total
        return self._clamp_score(score)

    def grade_task_efficiency(self) -> float:
        """Score based on progress score vs max possible"""
        max_possible = 15.0
        score = self.state.progress_score
        return self._clamp_score(score / max_possible)

    def evaluate(self):
        """Return 3+ graders for Phase 2 validator"""
        return {
            "exploration": self.grade_task_exploration(),
            "dependencies": self.grade_task_dependencies(),
            "efficiency": self.grade_task_efficiency()
        }
