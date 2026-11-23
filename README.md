# 🌤️ AgentWeather

AgentWeather is an intelligent, agentic weather platform combining real-time API data ingestion, machine learning-driven forecasting, and AI reasoning agents with an interactive Streamlit dashboard.

---

## 📁 Project Structure

```text
agentweather/
├── .github/workflows/        # CI/CD and automation workflows
│   └── ci.yml
├── src/
│   ├── config.py             # City coordinates, constants, and environment loader
│   ├── ingestion/            # Weather API data fetchers
│   ├── features/             # Feature engineering pipelines
│   ├── training/             # ML model training and evaluation
│   ├── agents/               # AI reasoning agents & advisory generators
│   └── utils/                # Logging and helper utilities
├── app/                      # Streamlit web application
│   └── main.py
├── notebooks/                # Exploratory Data Analysis (EDA) notebooks
├── tests/                    # Automated test suites
├── requirements.txt          # Python dependencies
├── .env                      # Secrets & credentials (NEVER commit to git)
├── .env.example              # Example environment template
├── .gitignore                # Git exclusions
└── README.md                 # Project documentation
```

---

## 🚀 Getting Started

### 1. Clone & Navigate
```bash
cd agentweather
```

### 2. Set Up Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
Copy `.env.example` to `.env` and fill in your keys:
```bash
cp .env.example .env
```

### 5. Run the Streamlit Dashboard
```bash
streamlit run app/main.py
```

### 6. Run Tests
```bash
pytest
```
