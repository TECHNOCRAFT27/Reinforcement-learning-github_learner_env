# 🔥 ROOT ENTRY FILE (FINAL CLEAN VERSION)

from server.github_learner_env_environment import GitHubLearnerEnv as _Env


# ✅ Main class (validator uses this)
class GitHubLearnerEnv(_Env):
    pass


# ✅ Global function (validator sometimes expects this)
def get_tasks(env=None):
    if env is None:
        env = GitHubLearnerEnv()
    return env.get_tasks()


# ✅ Compatibility alias
def tasks(env=None):
    return get_tasks(env)
