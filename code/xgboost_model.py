import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import confusion_matrix, accuracy_score
from xgboost import XGBClassifier

TRAIN_PATH = "data/clean/train_adaboost.csv"
TEST_PATH  = "data/clean/test_adaboost.csv"
NUM = ["Debt_to_Equity", "Profit_Margin", "log_Assets"]
CAT = ["sector"]


def main():
    train = pd.read_csv(TRAIN_PATH)
    test  = pd.read_csv(TEST_PATH)

    pre = ColumnTransformer([
        ("num", "passthrough", NUM),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
    ]).fit(train[NUM+CAT])

    X_tr_full = pre.transform(train[NUM+CAT])
    X_te      = pre.transform(test[NUM+CAT])
    y_tr_full = train["HighROA"].values
    y_te      = test["HighROA"].values
    feat_names = NUM + list(pre.named_transformers_["cat"].get_feature_names_out(CAT))

    # --- Demo only: what early stopping would do on 8 validation rows ---
    X_tr, X_va, y_tr, y_va = train_test_split(
        X_tr_full, y_tr_full, test_size=0.25, random_state=1, stratify=y_tr_full)
    es = XGBClassifier(
        n_estimators=500, learning_rate=0.1, max_depth=3,
        early_stopping_rounds=30, eval_metric="logloss",
        random_state=42, verbosity=0)
    es.fit(X_tr, y_tr, eval_set=[(X_va, y_va)], verbose=False)
    print(f"[demo] early stopping found best_iteration = {es.best_iteration}")
    print("[demo] on 8 rows this is unreliable; final model below does not use it.")

    # --- Final model: fixed, conservative, trained on 100% of train ---
    xgb = XGBClassifier(
        n_estimators=100, learning_rate=0.05, max_depth=2,
        reg_lambda=1.0, subsample=0.9, colsample_bytree=0.9,
        eval_metric="logloss", random_state=42, verbosity=0)
    xgb.fit(X_tr_full, y_tr_full, verbose=False)

    pred = xgb.predict(X_te)
    cm   = confusion_matrix(y_te, pred)
    acc  = accuracy_score(y_te, pred)

    print(f"XGBoost (fixed: n=100, lr=0.05, depth=2) test accuracy = {acc:.4f}")
    print("Confusion matrix:\n", cm)

    imp = pd.Series(xgb.feature_importances_, index=feat_names).sort_values(ascending=False)
    print("\nTop features:\n", imp.head(5))


if __name__ == "__main__":
    main()