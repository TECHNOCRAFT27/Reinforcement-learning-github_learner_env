# client.py

from typing import Dict

from openenv.core import EnvClient
from openenv.core.client_types import StepResult
from openenv.core.env_server.types import State

from .models import Action, Observation


class GithubLearnerEnv(
    EnvClient[Action, Observation, State]
):

    def _step_payload(self, action: Action) -> Dict:
        return action.model_dump()

    def _parse_result(self, payload: Dict) -> StepResult[Observation]:
        obs = Observation(**payload.get("observation"))

        return StepResult(
            observation=obs,
            reward=obs.reward,   # ✅ from observation
            done=obs.done,       # ✅ from observation
    ) 

    def _parse_state(self, payload: Dict) -> State:
        return State(**payload) 
