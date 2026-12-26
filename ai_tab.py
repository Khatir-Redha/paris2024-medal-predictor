import os, time, gradio as gr, joblib, numpy as np, pandas as pd

model = joblib.load("model.joblib")
run = None
if os.getenv("WANDB_API_KEY"):
    import wandb
    run = wandb.init(project="seds-2026-medal", name="inference", job_type="monitoring")

NAMES = ["Seed", "Gap to fastest", "Gap to 3rd fastest", "Finalists",
         "Improvement between rounds", "Previous race place", "Rounds raced"]

def log(data):
    if run: run.log(data)

COLS = ["Finalist", "Previous time (s)", "Previous place", "First-round time (s, optional)"]
EXAMPLE = [["Athlete %s" % c, t, pl, None] for c, t, pl in zip("ABCDEFGH",
           [47.2, 47.5, 47.8, 48.0, 48.1, 48.2, 48.3, 48.4], [1, 1, 2, 2, 3, 3, 4, 4])]

def to3(p):
    z=np.log(p/(1-p)); lo,hi=-20,20
    for _ in range(60):
        c=(lo+hi)/2
        if (1/(1+np.exp(-(z+c)))).sum()>3: hi=c
        else: lo=c
    return 1/(1+np.exp(-(z+c)))
def predict(table):
    start = time.time()
    d = table.copy()
    d.columns = ["name", "t", "place", "first"]
    for c in ["t", "place", "first"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["t", "place"])
    if len(d) < 6 or (d.t <= 0).any() or (d.place < 1).any():
        raise gr.Error("Enter at least 6 finalists, each with a positive time and place.")
    third = d.t.nsmallest(3).iloc[-1]
    x = pd.DataFrame({
        "seed": d.t.rank(method="min"), "gap_best": (d.t / d.t.min() - 1) * 100,
        "gap_third": (d.t / third - 1) * 100, "finalists": len(d),
        "change": ((d.t / d["first"] - 1) * 100).fillna(0), "prev_rank": d.place,
        "rounds": d["first"].notna().astype(int) + 1})[list(model.feature_names_in_)]
    p = to3(model.predict_proba(x)[:, 1].clip(1e-6, 1 - 1e-6))
    effect = model[1].coef_[0] * model[0].transform(x)
    why = [NAMES[abs(row).argmax()] + (" (helps)" if row[abs(row).argmax()] > 0 else " (hurts)")
           for row in effect]
    result = pd.DataFrame({"Finalist": d["name"], "Medal probability (%)": (p * 100).round(1),
                           "Main factor": why}).sort_values("Medal probability (%)", ascending=False)
    if run: log({"query": wandb.Table(dataframe=d.astype(str)), "prediction": wandb.Table(dataframe=result)})
    log({"mean_probability": float(p.mean()), "max_probability": float(p.max()),
         "finalists": len(d), "latency_ms": (time.time() - start) * 1000})
    return result

def feedback(value):
    log({"feedback": int(value == "Looks right")})
    gr.Info("Thanks, recorded." if run else "W&B is off, so this wasn't saved.")

def build():
    gr.Markdown("## Medal chances before the final\nEnter every finalist in one timed event. "
                "Probabilities are adjusted to add up to three medals, so include ALL finalists. They are estimates, not guarantees.")
    table = gr.Dataframe(value=EXAMPLE, headers=COLS, type="pandas", interactive=True,
                         datatype=["str", "number", "number", "number"])
    go = gr.Button("Predict medal probabilities", variant="primary")
    out = gr.Dataframe(label="Predictions")
    vote = gr.Radio(["Looks right", "Looks wrong"], label="Feedback")
    go.click(predict, table, out)
    vote.input(feedback, vote)

