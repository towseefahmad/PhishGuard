
# 🛡️ PhishGuard
### Machine Learning-Assisted Phishing URL Detection System

PhishGuard is a Python-based web application designed to analyze URLs and identify potentially suspicious or phishing links using a combination of Machine Learning and heuristic-based detection.

The application provides risk scoring, detection explanations, analytics, scan history, and downloadable PDF reports.

---

## 📸 Application Preview

### Dashboard
![PhishGuard Dashboard](screenshots/dashboard.png)

### Dashboard Analytics
![PhishGuard Analytics](screenshots/dashboard2.png)

---

## ✨ Features

- Machine Learning-based URL classification.
- Heuristic-based URL analysis.
- Hybrid risk scoring system.
- Suspicious URL pattern detection.
- IP address-based URL detection.
- HTTPS and URL structure analysis.
- Risk classification: High Risk, Suspicious, Lower Risk.
- Detailed detection explanations.
- SQLite scan history database.
- Analytics dashboard with risk statistics.
- PDF analysis reports.

---

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Flask | Web application framework |
| Scikit-learn | Machine Learning |
| Pandas | Dataset processing |
| Joblib | Model serialization |
| SQLite | Scan history storage |
| HTML/CSS | Frontend |
| ReportLab | PDF reporting, if used by the report module |

---

## ⚙️ Detection Methodology

PhishGuard uses a hybrid detection approach.

### 1. Machine Learning Detection

The application extracts URL characteristics and passes them to a previously trained ML model.

Features include:

- URL length
- Hostname length
- Number of dots and hyphens
- Special characters
- Numeric characters
- HTTPS usage
- IP address presence
- Suspicious keywords
- Subdomain count

### 2. Heuristic Analysis

The application checks for suspicious URL characteristics, including:

- Missing HTTPS
- IP addresses used as hostnames
- Unusually long URLs
- Multiple subdomains
- Suspicious keywords
- Embedded @ symbols

### 3. Hybrid Risk Scoring

The experimental combined score uses:

- 65% Machine Learning score
- 35% Heuristic score

Risk classification:

| Score | Classification |
|---|---|
| 70–100 | High Risk |
| 40–69 | Suspicious |
| 0–39 | Lower Risk |

**Note:** The combined score is an experimental risk indicator, not a calibrated probability of phishing.

---

## 📂 Project Structure

```text
PhishGuard/
│
├── app.py
├── features.py
├── train_model.py
├── prepare_dataset.py
├── phishing_model.pkl
├── phishing_urls.csv
├── phishing_feed.txt
├── requirements.txt
├── README.md
│
├── static/
│   └── style.css
│
├── templates/
│   ├── base.html
│   ├── index.html
│   └── detail.html
│
└── screenshots/
    ├── dashboard.png
    └── dashboard2.png
```

---

## 🚀 Installation and Setup

### Prerequisites

- Python 3.10 or later (use a version compatible with your dependencies).
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/towseefahmad/PhishGuard.git
```

### 2. Navigate into the project

```bash
cd PhishGuard
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows:

```powershell
venv\Scripts\activate
```

Linux:

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

---

## 🔐 Security and Limitations

- The application does not visit submitted URLs.
- Results are based on experimental ML and heuristic analysis.
- A lower-risk result does not guarantee that a website is safe.
- HTTPS alone does not establish website legitimacy.
- The model may produce false positives and false negatives.
- The application is intended for educational and research purposes.

---

## 🔮 Future Improvements

- Integrate real-time threat intelligence feeds.
- Improve model training and evaluation.
- Add domain reputation analysis.
- Introduce explainable AI techniques.
- Improve URL normalization and validation.
- Add automated security testing.
- Improve deployment and production security.

---

## 👨‍💻 Author

**Towseef Ahmad Ganie**

BCA Graduate | Cybersecurity Enthusiast

GitHub: https://github.com/towseefahmad

---

## ⚠️ Disclaimer

PhishGuard is an educational cybersecurity project. It should not be considered a replacement for professional security solutions or established browser protection systems.

Use responsibly.
# 🛡️ PhishGuard — ML-Based Phishing URL Detection



PhishGuard is an educational cybersecurity project that uses Machine Learning and heuristic analysis to identify potentially malicious URLs.



It analyzes URL characteristics, estimates phishing risk, and generates downloadable PDF reports.



## 🚀 Features



\- Machine-learning-based URL classification.

\- Random Forest classifier.

\- URL feature extraction.

\- Heuristic-based risk assessment.

\- Combined risk scoring.

\- Flask web application.

\- Scan history and analytics dashboard.

\- Detailed detection findings.

\- Downloadable PDF reports.



## 🧠 Machine Learning



\*\*Algorithm:\*\* Random Forest Classifier



\*\*Training configuration:\*\*

\- Estimators: 200

\- Maximum depth: 15

\- Class weighting: Balanced

\- Train/test split: 80/20



### Dataset



\- Total samples: 10,219

\- Legitimate URLs: 10,000

\- Phishing URLs: 219



The dataset is highly imbalanced, which is an important limitation when interpreting model performance.



### Validation



The project includes:

\- Stratified train/test evaluation.

\- Host-based group validation.

\- Confusion matrix analysis.

\- Feature importance analysis.

\- Controlled unseen-URL testing.



Initial evaluations reported 100% accuracy. These results should not be interpreted as evidence of equivalent real-world detection performance.



## 🔍 Extracted URL Features



PhishGuard analyzes:

\- URL length

\- Hostname length

\- Number of dots and hyphens

\- Special characters

\- Digit count

\- HTTPS usage

\- IP address usage

\- Suspicious keywords

\- Subdomain count



## 🛠️ Technology Stack



\- Python

\- Flask

\- Scikit-learn

\- Pandas

\- NumPy

\- Joblib

\- HTML

\- CSS



## 📂 Project Structure



```text

PhishGuard/

├── app.py

├── features.py

├── train\_model.py

├── prepare\_dataset.py

├── phishing\_model.pkl

├── phishing\_urls.csv

├── requirements.txt

├── README.md

├── static/

│   └── style.css

├── templates/

│   ├── base.html

│   ├── index.html

│   └── detail.html

└── screenshots/

```



## ⚙️ Installation



Clone the repository:



```bash

git clone https://github.com/towseefahmad/PhishGuard.git

cd PhishGuard

```



Create a virtual environment:



```bash

python -m venv venv

```



Activate it on Windows:



```powershell

venv\\Scripts\\activate

```



Install dependencies:



```bash

pip install -r requirements.txt

```



Run the application:



```bash

python app.py

```



Open:



```text

http://127.0.0.1:5000

```



## 📸 Screenshots



Project screenshots are available in the `screenshots/` directory.



## ⚠️ Disclaimer



PhishGuard is an educational cybersecurity project. Its predictions are experimental and should not be treated as verified probabilities or definitive proof that a URL is malicious or safe.



The application does not visit submitted websites.



## 👨‍💻 Author



\*\*Towseef Ahmad Ganie\*\*



BCA Graduate | Cybersecurity Enthusiast



GitHub: https://github.com/towseefahmad



\---



\*Built as an educational cybersecurity and machine learning project.\*



