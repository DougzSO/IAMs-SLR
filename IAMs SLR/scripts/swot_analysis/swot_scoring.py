# swot_scoring_updated.py
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt

# ---------- CONFIG ----------
INPUT_FILE = "top8_swot_template.xlsx"  # or .csv
OUTPUT_FILE = "swot_scoring_results.xlsx"
ALPHA = 0.6  # default weight between Resilience Potential and Policy Opportunity
ALPHA_VALUES = [0.4, 0.5, 0.6, 0.7, 0.8]  # for sensitivity analysis
# ----------------------------

# NEW Likert columns aligned to your relevance criteria
S_ITEMS = [
    "S1_IAM_energy_focus",
    "S2_sectoral_feedbacks",
    "S3_methodological_transparency"
]
W_ITEMS = [
    "W1_missing_physical_risk_analysis",
    "W2_coarse_spatial_resolution",
    "W3_no_adaptation_cost_accounting"
]
O_ITEMS = [
    "O1_integrate_adaptation_costs",
    "O2_use_highres_climate_data",
    "O3_stakeholder_equity_design"
]
T_ITEMS = [
    "T1_absence_climate_justice",
    "T2_model_assumption_bias",
    "T3_policy_misalignment_from_costs"
]

ALL_SWOT_COLS = S_ITEMS + W_ITEMS + O_ITEMS + T_ITEMS

def read_input(path):
    if not os.path.exists(path):
        print(f"Input file '{path}' not found. Creating template for you to fill.")
        df_template = pd.DataFrame({
            "paper_id": range(1,9),
            "doi": [""]*8,
            "title": [""]*8,
            "author": [""]*8
        })
        for c in ALL_SWOT_COLS:
            df_template[c] = np.nan
        df_template.to_excel(path, index=False)
        print(f"Template created: {path}. Please fill the Likert scores (1-5) and rerun.")
        raise SystemExit
    if path.lower().endswith(".xlsx") or path.lower().endswith(".xls"):
        df = pd.read_excel(path, dtype=object)
    else:
        df = pd.read_csv(path, dtype=object)
    return df

def check_columns(df):
    missing = [c for c in ALL_SWOT_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing SWOT Likert columns in input: {missing}")

def compute_scores(df, alpha=ALPHA):
    df_out = df.copy()
    # compute raw means (ignore NaN)
    df_out['S_mean_raw'] = df_out[S_ITEMS].astype(float).mean(axis=1)
    df_out['W_mean_raw'] = df_out[W_ITEMS].astype(float).mean(axis=1)
    df_out['O_mean_raw'] = df_out[O_ITEMS].astype(float).mean(axis=1)
    df_out['T_mean_raw'] = df_out[T_ITEMS].astype(float).mean(axis=1)
    # normalize 0..1
    df_out['S_norm'] = (df_out['S_mean_raw'] - 1.0) / 4.0
    df_out['W_norm'] = (df_out['W_mean_raw'] - 1.0) / 4.0
    df_out['O_norm'] = (df_out['O_mean_raw'] - 1.0) / 4.0
    df_out['T_norm'] = (df_out['T_mean_raw'] - 1.0) / 4.0
    # handle possible NaNs gracefully
    for col in ['S_norm','W_norm','O_norm','T_norm']:
        df_out[col] = df_out[col].replace([np.inf, -np.inf], np.nan)
    # RP and PO
    df_out['RP'] = df_out['S_norm'] - df_out['W_norm']   # resilience potential
    df_out['PO'] = df_out['O_norm'] - df_out['T_norm']   # policy opportunity
    # SPS with alpha and sensitivity list
    df_out[f"SPS_alpha_{alpha:.2f}"] = alpha * df_out['RP'] + (1.0 - alpha) * df_out['PO']
    for a in ALPHA_VALUES:
        key = f"SPS_alpha_{a:.2f}"
        df_out[key] = a * df_out['RP'] + (1.0 - a) * df_out['PO']
    return df_out

def save_results(df_out, path=OUTPUT_FILE):
    df_out.to_excel(path, index=False)
    print(f"Results saved to {path}")

def plot_quadrant(df_out, out_png="swot_quadrant.png"):
    plt.figure(figsize=(7,7))
    plt.axhline(0, color='k', linewidth=0.7)
    plt.axvline(0, color='k', linewidth=0.7)
    plt.scatter(df_out['RP'], df_out['PO'], s=100)
    for _, row in df_out.iterrows():
        label = str(row.get('paper_id') or row.get('doi') or str(row.get('title'))[:30])
        plt.text(row['RP']+0.01, row['PO']+0.01, label, fontsize=9)
    plt.xlabel('Resilience Potential (RP)')
    plt.ylabel('Policy Opportunity (PO)')
    plt.title('SWOT Quadrant: RP vs PO')
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_png, dpi=150)
    print(f"Quadrant plot saved: {out_png}")

def run_all(path, alpha=ALPHA):
    df = read_input(path)
    check_columns(df)
    df_out = compute_scores(df, alpha=alpha)
    save_results(df_out)
    plot_quadrant(df_out)

if __name__ == "__main__":
    try:
        run_all(INPUT_FILE, alpha=ALPHA)
    except SystemExit:
        pass
    except Exception as e:
        print("Error:", e)
        raise
