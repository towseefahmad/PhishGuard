
import pandas as pd
import joblib

from urllib.parse import urlparse
from features import extract_features

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    balanced_accuracy_score
)

DATASET = "phishing_urls.csv"


def main():

    print("[+] Loading dataset...")

    df = pd.read_csv(DATASET)
    df = df.dropna(subset=["url", "label"]).copy()

    df["url"] = df["url"].astype(str)
    df["label"] = df["label"].astype(int)

    # Extract hostname
    df["host"] = df["url"].apply(
        lambda u: (
            urlparse(
                u if "://" in u else "http://" + u
            ).hostname or ""
        ).lower()
    )

    print("[+] Extracting features...")

    X = pd.DataFrame(
        [extract_features(url) for url in df["url"]]
    )

    y = df["label"]
    groups = df["host"]

    print("[+] Performing host-based split...")

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.20,
        random_state=42
    )

    train_idx, test_idx = next(
        splitter.split(X, y, groups)
    )

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]
    y_test = y.iloc[test_idx]

    train_hosts = set(groups.iloc[train_idx])
    test_hosts = set(groups.iloc[test_idx])

    overlap = train_hosts.intersection(test_hosts)

    print("\n========== SPLIT RESULTS ==========")
    print("Training samples:", len(X_train))
    print("Testing samples:", len(X_test))
    print("Training hosts:", len(train_hosts))
    print("Testing hosts:", len(test_hosts))
    print("Overlapping hosts:", len(overlap))

    assert len(overlap) == 0, "Host leakage detected!"

    print("\n[+] Training Random Forest...")

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    print("[+] Evaluating model...")

    predictions = model.predict(X_test)

    print("\n========== GROUP VALIDATION RESULTS ==========")

    print(
        "Accuracy:",
        round(accuracy_score(y_test, predictions) * 100, 2),
        "%"
    )

    print(
        "Balanced accuracy:",
        round(
            balanced_accuracy_score(y_test, predictions) * 100,
            2
        ),
        "%"
    )

    print("\nClassification report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=[0, 1],
            target_names=["Legitimate", "Phishing"],
            zero_division=0
        )
    )

    print("Confusion matrix:")
    print(confusion_matrix(y_test, predictions, labels=[0, 1]))


if __name__ == "__main__":
    main()
