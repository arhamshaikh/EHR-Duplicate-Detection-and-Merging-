import gradio as gr
import pandas as pd
import json
from difflib import SequenceMatcher
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import cpu_count
import warnings
warnings.filterwarnings("ignore")

DATA_FILE = "registration (2).csv"

# -------------------- Utility Functions --------------------

def text_similarity(x, y):
    if pd.isna(x) or pd.isna(y):
        return 0.0
    x, y = str(x).lower().strip(), str(y).lower().strip()
    if not x or not y:
        return 0.0
    if x == y:
        return 1.0
    return SequenceMatcher(None, x, y).ratio()

def prepare_dataset():
    df = pd.read_csv(DATA_FILE, dtype=str, low_memory=False)
    df = df.head(10000)

    df["full_name"] = (df["f_name"].fillna("") + " " + df["l_name"].fillna("")).str.strip()
    df["fn_clean"] = df["f_name"].fillna("").str.lower().str.strip()
    df["ln_clean"] = df["l_name"].fillna("").str.lower().str.strip()

    return df

# -------------------- Exact Matching --------------------

def exact_name_dob(df):
    temp = df.copy()
    temp["date_of_birth"] = temp["date_of_birth"].fillna("NA")
    grouped = temp.groupby(["full_name", "date_of_birth"]).filter(lambda x: x["member_uuid"].nunique() > 1)

    results = []
    for _, g in grouped.groupby(["full_name", "date_of_birth"]):
        results.append({
            "type": "exact_fullname_dob",
            "records": g.to_dict("records"),
            "similarity": 1.0
        })
    return results

def exact_registration(df):
    valid = df[df["registration_id"].notna()]
    grouped = valid.groupby("registration_id").filter(lambda x: x["member_uuid"].nunique() > 1)

    return [{
        "type": "exact_registration_id",
        "records": g.to_dict("records"),
        "similarity": 1.0
    } for _, g in grouped.groupby("registration_id")]

# -------------------- Fuzzy Matching --------------------

def compare_dob_pair(args):
    r1, r2, threshold = args
    # Check if names are identical
    if r1.fn_clean == r2.fn_clean and r1.ln_clean == r2.ln_clean:
        return None

    fs = text_similarity(r1.f_name, r2.f_name)
    ls = text_similarity(r1.l_name, r2.l_name)

    if max(fs, ls) >= threshold and max(fs, ls) < 1:
        return {
            "type": "fuzzy_same_dob",
            "records": [r1._asdict(), r2._asdict()],
            "similarity": max(fs, ls),
            "f_name_similarity": fs,
            "l_name_similarity": ls
        }
    return None

def fuzzy_same_dob(df, threshold):
    valid = df[df["date_of_birth"].notna()]
    results = []

    for _, group in valid.groupby("date_of_birth"):
        rows = list(group.itertuples(index=False))
        pairs = [(rows[i], rows[j], threshold)
                 for i in range(len(rows))
                 for j in range(i+1, len(rows))]

        with ThreadPoolExecutor(max_workers=min(4, cpu_count())) as ex:
            matches = ex.map(compare_dob_pair, pairs)
            results.extend([m for m in matches if m])
    return results

# -------------------- Controller --------------------

def run_detection(mode, threshold, limit):
    df = prepare_dataset()

    if mode == "Exact: Same Name + DOB":
        matches = exact_name_dob(df)
    elif mode == "Exact: Same Registration ID":
        matches = exact_registration(df)
    elif mode == "Fuzzy: Similar Names, Same DOB":
        matches = fuzzy_same_dob(df, threshold)
    else:
        matches = []

    matches = sorted(matches, key=lambda x: x["similarity"], reverse=True)[:limit]
    return matches

# -------------------- UI --------------------

with gr.Blocks(title="EHR Duplicate Detector") as app:
    gr.Markdown("## 🔍 EHR Duplicate Detection System")

    mode = gr.Dropdown(
        ["Exact: Same Name + DOB", "Exact: Same Registration ID", "Fuzzy: Similar Names, Same DOB"],
        value="Exact: Same Name + DOB",
        label="Detection Mode"
    )

    threshold = gr.Slider(0.5, 1.0, 0.85, step=0.05, label="Similarity Threshold")
    limit = gr.Slider(10, 200, 50, step=10, label="Max Results")

    btn = gr.Button("Detect Duplicates")
    output = gr.JSON()

    btn.click(
        fn=run_detection,
        inputs=[mode, threshold, limit],
        outputs=output
    )

if __name__ == "__main__":
    app.launch(server_port=7862)
