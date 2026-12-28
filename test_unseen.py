from features import extract_features
import joblib
import pandas as pd

model = joblib.load("phishing_model.pkl")

tests = [
    "https://google.com",
    "https://github.com",
    "https://microsoft.com",
    "https://amazon.com",
    "http://secure-login-account-verify.example.com/login",
    "http://192.0.2.10/login/verify/account",
    "https://paypal-security-check.example.com/verify",
    "https://accounts.google.com",
    "http://free-gift-account-verify.example.com/login",
    "https://cloudflare.com"
]

print("\nPHISHGUARD UNSEEN URL TEST")
print("=" * 65)

for url in tests:
    features = pd.DataFrame([extract_features(url)])
    prediction = model.predict(features)[0]
    probability = model.predict_proba(features)[0][1] * 100

    verdict = "PHISHING" if prediction == 1 else "LEGITIMATE"

    print(f"\nURL: {url}")
    print(f"Prediction: {verdict}")
    print(f"Phishing score: {probability:.2f}%")
