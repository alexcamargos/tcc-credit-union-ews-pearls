import sys
import json
from pathlib import Path
import pandas as pd
import numpy as np
import shap
import matplotlib.pyplot as plt
import matplotlib

# Set matplotlib backend to Agg to avoid display issues
matplotlib.use('Agg')

# Definindo consistência visual e acessibilidade
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 12,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.titlesize": 16,
    "axes.grid": True,
    "grid.alpha": 0.5,
    "grid.linestyle": "--",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.prop_cycle": plt.cycler("color", ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#56B4E9", "#F0E442", "#CC79A7", "#000000"])
})

sys.path.insert(0, r"c:\WorkspaceHub\SourceHub\tcc_dsa_usp-esalq")

from src.modeling.evaluation.visualizer import plot_waterfall_auditoria
from src.modeling.orchestration import load_reproducibility_bundle

def generate():
    OUTPUT_ROOT = Path(r"c:\WorkspaceHub\SourceHub\tcc_dsa_usp-esalq\notebook\03_modeling\03.3_pipeline\outputs\xgboost")
    bundle_dir = OUTPUT_ROOT / "reproducibility" / "cost"
    bundle = load_reproducibility_bundle(bundle_dir)
    
    pipe = bundle["model_final"]
    X_test = bundle["X_test"]
    
    preprocessing = pipe[:-1]
    feature_names = list(preprocessing.get_feature_names_out())
    X_model = preprocessing.transform(X_test)
    if isinstance(X_model, pd.DataFrame):
        X_model = X_model.copy()
        X_model.columns = feature_names
    else:
        X_model = pd.DataFrame(X_model, index=X_test.index, columns=feature_names)
        
    sample_n = min(500, len(X_model))
    x_shap = X_model.sample(n=sample_n, random_state=42) if sample_n < len(X_model) else X_model

    xgb_estimator = pipe.named_steps["model"].model
    explainer = shap.TreeExplainer(xgb_estimator)
    shap_values = explainer(x_shap)
    
    test_predictions = bundle["test_predictions"]
    y_prob_test = test_predictions["__y_prob__"].to_numpy(dtype=float)
    
    prob_by_index = pd.Series(y_prob_test, index=X_test.index)
    top_risk_indices = prob_by_index.loc[x_shap.index].sort_values(ascending=False).head(10).index
    
    target_name = "comlurb".lower()
    
    for row_index in top_risk_indices:
        institution_name = str(X_test.loc[row_index, "nome_instituicao"]) if "nome_instituicao" in X_test.columns else f"observação {row_index}"
        probability = float(prob_by_index.loc[row_index])
        
        if target_name in institution_name.lower():
            print(f"Found: {institution_name} with probability {probability}")
            sample_position = int(x_shap.index.get_loc(row_index))
            
            # create the plot
            plot_waterfall_auditoria(
                indice_referencia=sample_position,
                nome_instituicao=institution_name,
                probabilidade=probability,
                shap_values_instancia=shap_values[sample_position],
                num_features=min(10, x_shap.shape[1]),
                show_title=False
            )
            
            fig = plt.gcf()
            output_path = r"c:\WorkspaceHub\SourceHub\tcc_dsa_usp-esalq\scripts\scratch\shap_waterfall_comlurb_audit.png"
            fig.savefig(output_path, dpi=160, bbox_inches="tight")
            print(f"Saved to {output_path}")
            return
            
    print("Could not find the target institution in top 10.")

if __name__ == "__main__":
    generate()
