# Paris 2024 Medal Predictor (SEDS 2026 Team Project)

A comprehensive data analysis dashboard and machine learning prediction system for the Paris 2024 Summer Olympic Games, featuring interactive data exploration, an ML-powered medal predictor for finalists, W&B MLOps tracking, and deployment on Render.

---

## Links

- **GitHub Repository:** [https://github.com/Khatir-Redha/paris2024-medal-predictor](https://github.com/Khatir-Redha/paris2024-medal-predictor)
- **Weights & Biases (W&B):** [https://forge.coreweave.com/wandb/khaled05gamer-lab/olympic-medal-mlops](https://forge.coreweave.com/wandb/khaled05gamer-lab/olympic-medal-mlops)
- **Live App:** [https://paris2024-medal-predictor.onrender.com/](https://paris2024-medal-predictor.onrender.com/)
- **Demo Video:** [Google Drive Video](https://drive.google.com/file/d/1cz4x2zR_L8A0ZrJkrydAHhn90k8KbEXs/view?usp=sharing)

---

## Features of Each App Tab

The Gradio web application (`app.py` & `ai_tab.py`) is structured into five interactive tabs:

1. **Overview:**
   - Interactive global filters for Country (NOC), Sport, and Medal Type (Gold, Silver, Bronze).
   - Real-time summary metrics (total athletes, countries, sports, medals, and events matching filters).
   - Donut chart showing medal distribution by type.
   - Bar chart displaying the Top 10 countries by medal count.

2. **Global:**
   - World choropleth map illustrating medal counts by country/ISO.
   - Sunburst hierarchical chart breaking down medals by continent, country, and discipline.
   - Grouped bar chart comparing medal distribution across continents.

3. **Athletes:**
   - Athlete search dropdown with an interactive profile card displaying name, country, disciplines, age, coach, height, and weight.
   - Statistical box plot of athlete age by sport.
   - Violin plot of athlete age grouped by gender.
   - Pie chart showing gender distribution among athletes.

4. **Schedule and Venues:**
   - Interactive timeline visualization of event schedules and medal sessions.
   - Plotly scatter map highlighting official Paris 2024 competition venues (e.g., Stade de France, Aquatics Centre, Bercy Arena, Eiffel Tower Stadium, Grand Palais, Invalides, Roland-Garros Stadium, Parc des Princes, La Concorde).

5. **AI Prediction:**
   - An ML inference tab evaluating whether a finalist in supported sports (Swimming, Athletics races/jumps/throws, Rowing, Canoe Sprint) will win a medal (finish in the top 3).
   - Inputs: Sport, Gender, Country code, Previous round (Heat/Semifinal), Place in previous round, Lane/start position in final, Athlete's result in that race, and Race winner's result.
   - Outputs: Predicted medal probability, binary verdict ("Medal predicted" / "No medal predicted"), an explainability table ("Why") showing feature contributions compared with typical values, and user feedback buttons ("Looks right" / "Looks wrong") with W&B logging integration.

---

## Dataset

- **Source:** Kaggle dataset [`piterfm/paris-2024-olympic-summer-games`](https://www.kaggle.com/datasets/piterfm/paris-2024-olympic-summer-games).
- **Setup:** Unzip the Kaggle archive so that all CSV files are placed inside the `data/` directory (including sport-specific results inside `data/results/`).
- **Core Files:** `athletes.csv`, `medals.csv`, `events.csv`, `schedules.csv`, `nocs.csv`, `coaches.csv`, `teams.csv`, `venues.csv`, and individual sport CSVs in `data/results/`.

---

## Setup and Run

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Khatir-Redha/paris2024-medal-predictor.git
   cd paris2024-medal-predictor
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables (optional for local tracking/logging):**
   Set your Weights & Biases credentials in your environment before running training or app tracking:
   ```bash
   export WANDB_API_KEY="your_wandb_api_key_here"
   export WANDB_ENTITY="your_wandb_entity_here"
   ```
   *(Never commit or expose API keys in source control.)*

4. **Run the application:**
   ```bash
   python app.py
   ```
   The app will launch locally at `http://127.0.0.1:7860`.

---

## Model

- **Question Answered:** Will this Olympic finalist in Swimming, Athletics, Rowing, or Canoe Sprint win a medal (finish in the top 3)?
- **Features (`F`):**
  - **Categorical (`CAT`):** `discipline_name`, `gender`, `stage`, `participant_country_code`
  - **Numerical (`NUM`):** `rank` (place in previous round), `start_order` (lane/start position in final), `gap_pct` (percentage performance gap behind the race winner in the previous round).
- **Algorithm & Pipeline:** Support Vector Classifier (`SVC`) with `class_weight="balanced"`, embedded in a scikit-learn Pipeline using `OneHotEncoder` (with minimum frequency thresholding), `SimpleImputer`, and `StandardScaler`. Selected via hyperparameter tuning across logistic regression, SVC, random forest, extra trees, and histogram gradient boosting.
- **Train/Test Split:** Stratified Group K-Fold (5 folds, grouped by event ID to prevent data leakage across rounds/heats of the same event).
- **Results & Baseline Comparison (Holdout Set):**
  - **Baseline (Previous round top 3 / rank <= 3):** F1 = `0.580`
  - **Trained ML Model (`model.joblib`):** F1 = `0.632`, AUC = `0.804`, Brier Score = `0.1625`
  - The machine learning model outperforms the simple baseline on F1 score and predictive calibration.

---

## Weights & Biases (W&B) MLOps

- **Training & Experiment Tracking (`train.ipynb`):**
  - Logs dataset artifacts (`medal-dataset`) with row counts and split files.
  - Runs Bayesian hyperparameter sweeps across model architectures optimizing cross-validation F1 (`cv_f1`).
  - Logs evaluation metrics (F1, precision, recall, accuracy, AUC, log loss) and compares model performance via bar charts.
  - Registers the trained production model artifact (`medal-classifier`) into the W&B Model Registry with evaluation plots (confusion matrix, ROC curve, and staged boosting loss curves).
- **Inference Logging (`ai_tab.py`):**
  - Logs live predictions to W&B (`olympic-medal-mlops`, `job_type="inference"`): input features, predicted probability (`probability`), binary medal prediction (`predicted_medal`), and latency (`latency_ms`).
  - Records user feedback ratings ("Looks right" / "Looks wrong") for quality monitoring.

---

## Deployment on Render

- Configured as a web service hosted on Render (`https://paris2024-medal-predictor.onrender.com/`).
- Automatically detects the `PORT` environment variable (`os.getenv("PORT")`), binding the Gradio server to `0.0.0.0` with the required port.

---

## Limitations

The code and dataset confirm the following limitations:
- **Single Games Scope:** Data is restricted to a single Olympic Games edition (Paris 2024 Kaggle dataset).
- **Independent Predictions:** Probabilities are predicted per finalist independently and do not necessarily sum to exactly three medals per event.
- **Lane Seeding:** Lane / start position (`start_order`) in the final reflects seeding or assignment rather than a direct causal mechanism.
- **Approximate Coordinates:** Venue coordinates in the schedule map are approximate (`VEN` dictionary in `app.py`).
- **No Athlete Photos:** The dataset does not contain athlete photo URLs; profiles display emoji icons (`👤`) and text-based details.

---

## Project Structure & Team Members

### Project Structure
```
paris2024-medal-predictor/
├── app.py               # Main Gradio application & dashboard tabs
├── ai_tab.py            # AI prediction tab & W&B inference logging
├── evaluate.py          # Model evaluation script
├── train.ipynb          # Jupyter notebook for data prep, model sweep & training
├── requirements.txt     # Python dependencies
├── model.joblib         # Trained production model pipeline
├── data/                # Kaggle Paris 2024 dataset CSV files
│   └── results/         # Sport-specific result CSV files
└── README.md
```

### Team Members
- Khatir Redha
- Belkacem Khalid
- Bouladja Aymen

*Note on Development & Git History:* The project was developed jointly. All commits were pushed from Khatir Redha's account, so the Git history does not reflect individual member contributions separately. All team members contributed across every stage of the project. No roles are artificially fabricated.
