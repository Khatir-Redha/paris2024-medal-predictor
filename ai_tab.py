import os, time, joblib, gradio as gr, pandas as pd

model = joblib.load("model.joblib")
F = ["discipline_name", "gender", "stage", "participant_country_code", "rank", "start_order", "gap_pct"]
LABELS = {"discipline_name": "Sport", "gender": "Gender", "stage": "Previous round",
          "participant_country_code": "Country", "gap_pct": "Gap to that race winner",
          "rank": "Place in previous round", "start_order": "Lane in the final"}
assert set(F) == set(model.feature_names_in_), "app inputs and saved model don't match: retrain"
_enc = model[0].named_transformers_["onehotencoder"]
COUNTRIES = sorted(_enc.categories_[3])
_run = None

def _log(data):
    global _run
    if not os.getenv("WANDB_API_KEY"):
        return False
    try:
        import wandb
        if _run is None:
            _run = wandb.init(project="olympic-medal-mlops", job_type="inference",
                              settings=wandb.Settings(init_timeout=60))
        _run.log(data)
        return True
    except Exception as e:
        print("W&B logging failed:", type(e).__name__, e, flush=True)
        return False

def _proba(values):
    return float(model.predict_proba(pd.DataFrame([values])[F])[0, 1])

def predict(sport, gender, country, stage, place, lane, mine, best):
    start = time.time()
    if place is not None and mine is not None and best is not None and place == 1 and mine != best:
        raise gr.Error("If you placed 1st, your result and the winner's result must be the same.")
    if None in (sport, gender, country, stage, place, lane, mine, best) or place < 1 or lane < 1 or mine <= 0 or best <= 0:
        raise gr.Error("Fill in every field. Place and lane start at 1.")
    x = {"discipline_name": sport, "gender": gender, "stage": stage, "rank": place, "start_order": lane,
         "participant_country_code": country, "gap_pct": abs(mine / best - 1) * 100}
    p = _proba(x)
    why = pd.DataFrame([[LABELS[f], round(100 * (p - _proba({**x, f: model.typical_[f]})), 1)] for f in F],
                       columns=["Factor", "Points compared with a typical value"])
    _log({**x, "probability": p, "predicted_medal": int(p >= model.threshold_),
          "latency_ms": (time.time() - start) * 1000})
    verdict = "Medal predicted" if p >= model.threshold_ else "No medal predicted"
    return {"Medal": p, "No medal": 1 - p}, why, verdict

def feedback(value, verdict):
    if not verdict:
        raise gr.Error("Make a prediction first.")
    saved = _log({"feedback": int(value == "Looks right"), "feedback_on": verdict})
    gr.Info("Recorded." if saved else "W&B is off, so this wasn't saved.")

def build_ai_tab():
    gr.Markdown("### Will this finalist win a medal?\nSwimming, athletics (races, jumps and throws), rowing and canoe sprint.")
    with gr.Row():
        with gr.Column():
            inputs = [
                gr.Dropdown(["Swimming", "Athletics", "Rowing", "Canoe Sprint"], value="Swimming", label="Sport"),
                gr.Radio([("Men", "M"), ("Women", "W"), ("Mixed", "X")], value="M", label="Gender"),
                gr.Dropdown(COUNTRIES, value="USA", label="Country code"),
                gr.Radio([("Heat / qualification", "Heat"), ("Semifinal", "Semifinal")], value="Semifinal", label="Previous round"),
                gr.Number(label="Place in that race", value=1, precision=0),
                gr.Number(label="Lane / start position in the final", value=4, precision=0),
                gr.Number(label="Your result in that race (seconds or metres)", value=47.5),
                gr.Number(label="Race winner's result", value=47.2)]
            go = gr.Button("Predict", variant="primary")
        with gr.Column():
            out = gr.Label(label="Probability")
            verdict = gr.Textbox(label="Verdict")
            why = gr.Dataframe(label="Why")
            vote = gr.Radio(["Looks right", "Looks wrong"], label="Feedback")
        go.click(predict, inputs, [out, why, verdict])
        go.click(lambda: None, None, vote)
    vote.input(feedback, [vote, verdict])

if __name__ == "__main__":
    with gr.Blocks() as demo:
        build_ai_tab()
    demo.launch()