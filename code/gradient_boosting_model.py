"""Standalone gradient boosting model for the Financial Performance project.

Run from the project root:
    python code/gradient_boosting_model.py

Reads:  data/clean/train_adaboost.csv
        data/clean/test_adaboost.csv
"""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import confusion_matrix, accuracy_score

TRAIN_PATH = "data/clean/train_adaboost.csv"
TEST_PATH  = "data/clean/test_adaboost.csv"
NUM = ["Debt_to_Equity", "Profit_Margin", "log_Assets"]
CAT = ["sector"]

def make_pre():
    return ColumnTransformer([
        ("num", "passthrough", NUM),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
    ])

def main():
    train = pd.read_csv(TRAIN_PATH)
    test  = pd.read_csv(TEST_PATH)

    gb = Pipeline([
        ("pre", make_pre()),
        ("m", GradientBoostingClassifier(
            n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42)),
    ]).fit(train[NUM+CAT], train["HighROA"])

    pred = gb.predict(test[NUM+CAT])
    cm   = confusion_matrix(test["HighROA"], pred)
    acc  = accuracy_score(test["HighROA"], pred)

    print("GradientBoosting test accuracy =", round(acc, 4))
    print("Confusion matrix:\n", cm)

if __name__ == "__main__":
    main()