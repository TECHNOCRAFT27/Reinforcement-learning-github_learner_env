from pydantic import BaseModel, Field
from typing import List, Optional


class State(BaseModel):
    episode_id: Optional[str] = None
    step_count: int = 0
    curriculum_level: int = 1

    # 🔥 IMPORTANT FIX: NO SET (Gradio hates it)
    mastered_skills: List[str] = Field(default_factory=list)

<<<<<<< HEAD:envs/github_learner_env/models.py
    mastered_skills: set[str] = set()
=======
>>>>>>> e72ca61 (fix: moved env files to root for validator):models.py
    steps_taken: int = 0
    progress_score: float = 0.0


class RepoInfo(BaseModel):
    id: int
    title: str
    description: str
    difficulty: int
    prereqs: List[str]
    skill: str


class Observation(BaseModel):
    available_repos: List[RepoInfo]
    current_state: State
    message: Optional[str] = None
    reward: float
    done: bool


class Action(BaseModel):
    repo_id: int
