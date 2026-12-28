
import pandas as pd
import joblib

from features import extract_features

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)


DATASET = "phishing_urls.csv"
MODEL_FILE = "phishing_model.pkl"


def main():

    print("[+] Loading dataset...")

    df = pd.read_csv(DATASET)

    if not {"url", "label"}.issubset(df.columns):
        raise ValueError("Dataset must contain url and label columns.")

    df = df.dropna(subset=["url", "label"])
    df["url"] = df["url"].astype(str)
    df["label"] = df["label"].astype(int)

    if set(df["label"].unique()) != {0, 1}:
        raise ValueError("Dataset must contain both labels: 0 and 1.")

    print(f"[+] Total samples: {len(df)}")
    print("[+] Extracting URL features...")

    X = pd.DataFrame(
        [extract_features(url) for url in df["url"]]
    )

    y = df["label"]

    print("[+] Splitting dataset...")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print(f"[+] Training samples: {len(X_train)}")
    print(f"[+] Testing samples: {len(X_test)}")

    print("[+] Training Random Forest model...")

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

    accuracy = accuracy_score(y_test, predictions)

    print("\n========== MODEL RESULTS ==========")

    print(f"\nAccuracy: {accuracy * 100:.2f}%")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=[0, 1],
            target_names=["Legitimate", "Phishing"],
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")

    print(confusion_matrix(y_test, predictions, labels=[0, 1]))

    print("\n[+] Saving trained model...")

    joblib.dump(model, MODEL_FILE)

    print(f"[SUCCESS] Model saved as {MODEL_FILE}")


if __name__ == "__main__":
    main()
