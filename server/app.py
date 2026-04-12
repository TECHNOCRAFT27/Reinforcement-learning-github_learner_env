from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

import gradio as gr
import matplotlib.pyplot as plt
import io
import base64

from server.github_learner_env_environment import GitHubLearnerEnv
from models import Action


# =========================
# APP + ENV
# =========================

app = FastAPI(title="GitHub Learner Env 🚀")
env = GitHubLearnerEnv()

reward_history = []
skill_history = []


class StepRequest(BaseModel):
    repo_id: int


# =========================
# FASTAPI ROUTES
# =========================

@app.get("/web")
async def redirect_web():
    return RedirectResponse(url="/")


@app.post("/reset")
async def reset_env():
    try:
        obs = env.reset()
        reward_history.clear()
        skill_history.clear()

        return {
            "observation": {
                "available_repos": [r.model_dump() for r in obs.available_repos],
                "current_state": obs.current_state.model_dump(),
                "message": obs.message
            },
            "reward": float(obs.reward),
            "done": bool(obs.done)
        }

    except Exception as e:
        return {
            "error": str(e)
        }


@app.post("/step")
async def step_env(request: StepRequest):
    try:
        action = Action(repo_id=request.repo_id)
        obs = env.step(action)

        reward_history.append(obs.reward)
        skill_history.append(len(env.state.mastered_skills))

        return {
            "observation": {
                "available_repos": [r.model_dump() for r in obs.available_repos],
                "current_state": obs.current_state.model_dump(),
                "message": obs.message
            },
            "reward": float(obs.reward),
            "done": bool(obs.done)
        }

    except Exception as e:
        return {
            "error": str(e)
        }


@app.get("/evaluate")
async def evaluate_env():
    return env.evaluate()


# =========================
# PLOTTING
# =========================
def make_plot(data, title):
    if not data:
        return None

    plt.figure()
    plt.plot(data)
    plt.title(title)
    plt.xlabel("Steps")
    plt.ylabel("Value")

    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    plt.close()  # 🔥 VERY IMPORTANT (memory fix)

    buf.seek(0)
    return buf  # ✅ RETURN BUFFER, NOT STRING


def gr_plots():
    reward_img = make_plot(reward_history, "Reward Curve 📈")
    skill_img = make_plot(skill_history, "Skill Growth 🧠")
    return reward_img, skill_img


# =========================
# GRADIO LOGIC
# =========================

def gr_reset():
    obs = env.reset()
    reward_history.clear()
    skill_history.clear()

    return (
        obs.current_state.model_dump(),
        obs.reward,
        obs.done,
        obs.message
    )


def gr_step(repo_id: int):
    action = Action(repo_id=repo_id)
    obs = env.step(action)

    reward_history.append(obs.reward)
    skill_history.append(len(env.state.mastered_skills))

    return (
        obs.current_state.model_dump(),
        obs.reward,
        obs.done,
        obs.message
    )


def gr_evaluate():
    return env.evaluate()


# =========================
# GRADIO UI
# =========================

with gr.Blocks() as demo:
    gr.Markdown("# 🚀 GitHub Learner Env Dashboard")

    with gr.Row():
        reset_btn = gr.Button("Reset")
        step_input = gr.Number(label="Repo ID", value=1)
        step_btn = gr.Button("Step")
        eval_btn = gr.Button("Evaluate")
        plot_btn = gr.Button("Show Graphs 📊")

    with gr.Row():
        state_out = gr.JSON(label="State")
        reward_out = gr.Number(label="Reward")
        done_out = gr.Checkbox(label="Done")
        msg_out = gr.Textbox(label="Message")

    eval_out = gr.JSON(label="Evaluation Scores")

    with gr.Row():
        reward_plot = gr.Image(label="Reward Curve")
        skill_plot = gr.Image(label="Skill Growth")

    # =========================
    # EVENTS
    # =========================

    reset_btn.click(
        gr_reset,
        outputs=[state_out, reward_out, done_out, msg_out]
    )

    step_btn.click(
        gr_step,
        inputs=[step_input],
        outputs=[state_out, reward_out, done_out, msg_out]
    )

    eval_btn.click(
        gr_evaluate,
        outputs=eval_out
    )

    plot_btn.click(
        gr_plots,
        outputs=[reward_plot, skill_plot]
    )


# =========================
# MOUNT GRADIO
# =========================

app = gr.mount_gradio_app(app, demo, path="/")


# =========================
# ENTRYPOINT
# =========================

def main():
    import uvicorn
    import os
    
    port = int(os.environ.get("PORT", 8000))

    if "SPACE_ID" in os.environ:
        uvicorn.run("server.app:app", host="0.0.0.0", port=port)
    else:
        uvicorn.run("server.app:app", host="0.0.0.0", port=port, reload=True)


if __name__ == "__main__":
    main()
