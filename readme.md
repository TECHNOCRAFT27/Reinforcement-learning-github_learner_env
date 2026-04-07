Prompt for Claude:
You are an expert RL environment developer helping me build a submission for the Meta PyTorch OpenEnv Hackathon (Scaler School of Technology, Round 1, deadline April 8, 2026).
Project Goal:
Build a mini reinforcement learning environment called "HackathonSkillPathfinder" (or "GitHubLearnerEnv") using the official OpenEnv framework.
Environment Concept:
The environment trains an agent to recommend the next best GitHub repository for a learner to study in order to quickly become proficient in PyTorch, OpenEnv, RL concepts, and agentic AI — specifically to prepare for this hackathon and contribute to OpenEnv-like projects.
It turns "learning path recommendation on GitHub" into a sequential decision-making MDP.
Core RL Components:
State: Learner's current skill profile (a set or binary vector of mastered topics/skills, e.g., "pytorch_basics", "openenv_init", "rl_rewards", "gymnasium_apis", "docker_deployment", etc.) + current step count + overall progress score.
Observation: Current skill vector + list of available repos with metadata (title, short description, difficulty level, list of prerequisite skills, relevance score to OpenEnv/PyTorch).
Action: Choose one repository ID (or name) to recommend/study next.
Step(action):
Check if prerequisites are satisfied.
Update the learner's mastered skills based on the repo.
Compute a balanced reward.
Return new observation, reward, terminated (done), truncated, info.
Reset(): Start a new learning episode from beginner state (no or minimal skills). Return initial observation.
Reward Design (critical):
+0.4 if prerequisites are met
+0.3 for high relevance to OpenEnv / PyTorch / RL / hackathon
+0.2–0.3 for new skills gained
Bonus if the repo helps reach "hackathon-ready" milestones (e.g., able to build a full OpenEnv env)
Penalty (-0.3 to -0.5) for redundant repos, jumping too far ahead (prereqs not met), or low-relevance suggestions
Small step penalty to encourage efficiency
Goal: A smart policy should clearly outperform random selection.
Requirements (must follow exactly for strong submission):
Use the official OpenEnv CLI structure: openenv init hackathon_skill_pathfinder
Define clean Pydantic dataclasses in models.py for:
State
Observation
Action
Implement the environment class in client.py (or wherever the main EnvClient lives) with proper reset(), step(), and state() methods.
Hardcode a curated list of 15–25 real, relevant GitHub repositories (static, no live API calls). Include:
Official OpenEnv repo
PyTorch RL tutorials
Gymnasium / Gym examples
Reasoning Gym / Wordle / Echo style envs
FinRL, CARLA, or other OpenEnv examples
Good beginner-to-advanced PyTorch agent repos
Define a simple prerequisite graph or matching logic.
Define multiple tasks/graders (at least 2–3), e.g.:
"Efficient learning path to OpenEnv mastery"
"Balanced exploration of diverse topics"
"Reach hackathon-ready level in minimal steps"
Customize the inference.py script (this is mandatory — the bootcamp stresses that without proper adaptation of this script, evaluation fails). It should run multiple episodes with a baseline policy, compute average reward, success rate, etc.
Make the environment deployable to Hugging Face Spaces (follow the generated Dockerfile and server setup).
Include a good README.md explaining the environment, why it's useful/meta for the hackathon, reward logic, and how to interact with it.
Additional Guidelines:
Keep it simple but non-trivial (not a toy random picker).
Ensure reproducibility: everything static/hardcoded.
Reward should be normalized (ideally in [0,1] range per step where possible).
Follow patterns from official examples: Echo, Reasoning Gym, Calendar, Wordle-style, etc.
Make the web interface/demo nice if possible.
Prioritize clean code, good comments, and correct OpenEnv API usage.
First, give me:
The complete recommended list of 15–25 repos with short descriptions, difficulty, and prerequisite skills.
Suggested skill list (10–15 skills).
Detailed reward function pseudocode.
Then, generate the full code for:
models.py
The main environment implementation (client.py or equivalent)
Key parts of inference.py
Any other important files or modifications.
Ask me for clarification if needed, but aim to produce production-ready, submission-quality code that can pass programmatic checks + get high LLM scoring from judges (Meta engineers will value usefulness, creativity, and solid reward design).
Start by confirming you understand the requirements, then provide the repo list and skill definitions.