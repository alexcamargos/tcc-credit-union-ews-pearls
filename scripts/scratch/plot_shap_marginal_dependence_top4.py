import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

# Adiciona o diretório raiz ao sys.path
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.modeling.evaluation.visualizer import plot_shap_marginal_dependence_grid
from src.modeling.orchestration import load_reproducibility_bundle

def _preprocessed_x_for_model(pipe, X_test: pd.DataFrame) -> pd.DataFrame:
    preprocessing = pipe[:-1]
    feature_names = list(preprocessing.get_feature_names_out())
    X_model = preprocessing.transform(X_test)
    if isinstance(X_model, pd.DataFrame):
        X_model = X_model.copy()
        X_model.columns = feature_names
        return X_model
    return pd.DataFrame(X_model, index=X_test.index, columns=feature_names)

def main():
    bundle_dir = project_root / "notebook" / "03_modeling" / "03.3_pipeline" / "outputs" / "xgboost" / "reproducibility" / "cost"
    print(f"Loading bundle from {bundle_dir}")
    bundle = load_reproducibility_bundle(bundle_dir)
    
    pipe = bundle["model_final"]
    X_test = bundle["X_test"]
    
    x_model = _preprocessed_x_for_model(pipe, X_test)
    sample_n = min(500, len(x_model))
    x_shap = (
        x_model.sample(n=sample_n, random_state=42)
        if sample_n < len(x_model)
        else x_model
    )
    
    # Dependendo da estrutura do pipeline, pega o modelo base
    if hasattr(pipe.named_steps["model"], "model"):
        xgb_estimator = pipe.named_steps["model"].model
    else:
        xgb_estimator = pipe.named_steps["model"]
    
    print("Calculating SHAP values...")
    explainer = shap.TreeExplainer(xgb_estimator)
    shap_values = explainer(x_shap)
    
    print("Finding top 4 features...")
    mean_abs = np.abs(shap_values.values).mean(axis=0)
    top_indices = np.argsort(mean_abs)[::-1][:4] # Apenas as 4 primeiras variáveis
    top_features = [x_shap.columns[i] for i in top_indices]
    
    print(f"Top 4 features: {top_features}")
    
    print("Generating plot...")
    plot_shap_marginal_dependence_grid(shap_values, top_features, colunas=2)
    
    output_path = project_root / "scripts" / "scratch" / "shap_marginal_dependence_top4.png"
    fig = plt.gcf()
    fig.savefig(output_path, dpi=160, bbox_inches="tight")
    print(f"Plot saved to {output_path}")

if __name__ == "__main__":
    main()
