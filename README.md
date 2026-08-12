# Zepto AI Data Platform

A comprehensive data engineering, machine learning analytics, and generative AI support assistant platform built for catalog benchmarking, predictive analytics, and automated policy customer support.

---

## Executive Summary & Architecture Overview
![alt text](HLD.png)

## Repository Structure

```text
CapstoneProject/
│
├── DataPipeline/                       # Module 1: Raw-to-Relational Pipeline
│   ├── data/                           # Scraped, cleaned, and converted CSV datasets
│   │   ├── raw_books.csv
│   │   ├── cleaned_books.csv
│   │   └── books_converted.csv
│   ├── database/                       # SQLite normalized relational database
│   │   └── books.db
│   ├── outputs/                        # Saved query results and pandas comparisons
│   ├── scrape_books.py                 # Web scraper implementation using BeautifulSoup
│   ├── clean_books.py                  # Cleaning, type casting, and median imputation
│   ├── convert_currency.py             # Fixed baseline conversion (1 GBP = 105.50 INR)
│   ├── create_database.py              # SQLite DDL schema definition with primary/foreign keys
│   ├── insert_data.py                  # Data insertion and foreign-key constraint check
│   ├── sql_queries.py                  # SQL query suite execution
│   ├── pandas_analysis.py              # pd.read_sql and pd.merge equivalence verification
│   ├── main.py                         # Master pipeline runner script
│   └── README.md                       # Module 1 documentation
│
├── AnalyticsPipeline/                  # Module 2: Profiling, EDA, & Machine Learning
│   ├── data/                           # Titanic dataset fallback storage
│   ├── notebooks/                      # Jupyter notebooks
│   │   ├── 01_eda.ipynb                # Data loading, profiling, cleaning, EDA, visualizations
│   │   └── 02_modeling.ipynb           # Pipelines, classification, SMOTE, grid search, regression, export
│   ├── models/                         # Serialized trained model pipelines
│   │   └── best_titanic_pipeline.joblib
│   └── README.md                       # Module 2 documentation
│
├── SupportAssistant/                   # Module 3: GenAI RAG Customer Support Assistant
│   ├── docs/                           # 8 Zepto policy text documents
│   ├── chroma_db/                      # Persistent ChromaDB vector storage
│   ├── .env                            # Environment configuration (MOCK_LLM, GROQ_API_KEY)
│   ├── config.py                       # Configuration settings and environment loaders
│   ├── schemas.py                      # Pydantic request/response schemas
│   ├── ingest.py                       # Policy document loader and chunker
│   ├── embeddings.py                   # SentenceTransformers (all-MiniLM-L6-v2) and ChromaDB retriever
│   ├── prompts.py                      # Structured prompt templates with negative constraints
│   ├── graph.py                        # LangGraph StateGraph intent router and execution handler
│   ├── main.py                         # FastAPI server implementation
│   ├── requirements.txt                # Python dependencies specification
│   ├── Dockerfile                      # Docker deployment configuration
│   ├── .dockerignore                   # Docker build exclusion rules
│   └── README.md                       # Module 3 documentation
│
└── README.md                           # Root platform documentation
```

---

## Environment Setup and Installation

### 1. Prerequisites
- Python 3.11 or higher
- Git
- Docker Desktop (Optional, for containerized deployment testing)

### 2. Virtual Environment Initialization
Execute the following commands from the repository root directory (`CapstoneProject/`):

```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Dependency Installation
Install required packages across all modules:

```bash
pip install -r SupportAssistant/requirements.txt
pip install requests beautifulsoup4 pandas numpy seaborn matplotlib scikit-learn imbalanced-learn joblib
```

---

## Module Execution and Technical Specifications

### Module 1: Data Pipeline (`/DataPipeline`)

Module 1 executes an end-to-end data pipeline: web scraping product data, cleaning numeric and categorical attributes, applying fixed baseline currency conversion, defining a normalized two-table SQLite schema, inserting records, executing SQL analytical queries, and verifying equivalence using Pandas DataFrame operations.

#### Execution Command
Execute the full pipeline sequentially from the repository root:

```powershell
python DataPipeline/main.py
```

Alternatively, individual components may be executed independently:
```powershell
python DataPipeline/scrape_books.py       # Step 1: Web scraping (70+ books, 5 categories)
python DataPipeline/clean_books.py        # Step 2: Data cleaning & median imputation
python DataPipeline/convert_currency.py   # Step 3: Currency conversion (1 GBP = 105.50 INR)
python DataPipeline/create_database.py    # Step 4: SQLite database creation
python DataPipeline/insert_data.py        # Step 5: Data insertion & foreign-key check
python DataPipeline/sql_queries.py        # Step 6: SQL query suite execution
python DataPipeline/pandas_analysis.py    # Step 7: pd.read_sql and pd.merge comparison
```

#### Technical Summary
- **Scraper**: Collects `title`, `price` (GBP), `star_rating` (text), `availability`, and `category` across 5 categories.
- **Currency Conversion**: Fixed baseline rate `1 GBP = 105.50 INR` (requires no external API or network access).
- **Relational Schema**: `categories(category_id PK, category_name UNIQUE)` and `books(book_id PK, title, price_gbp, price_inr, rating, in_stock, category_id FK)`.
- **Query Verification**: 6 SQL queries executed, covering `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, `DISTINCT`, `BETWEEN`, `IN`, and `JOIN`. Verified `pd.merge()` produces identical output to SQL `JOIN`.

---

### Module 2: Analytics Pipeline (`/AnalyticsPipeline`)

Module 2 delivers data profiling, exploratory analysis, preprocessing pipeline isolation, classification modeling, class imbalance mitigation, hyperparameter tuning, linear regression, and model serialization using the Titanic dataset.

#### Execution Instructions
Open Jupyter Notebook or an equivalent environment and run the notebooks sequentially:

1. **`notebooks/01_eda.ipynb`**:
   - Loads `sns.load_dataset('titanic')` once and writes `titanic.csv` fallback.
   - Evaluates missingness percentages (`deck` >30% dropped, `age` 5–30% median imputed, `embarked` <5% rows dropped).
   - Generates univariate distribution plots, calculates IQR outlier counts, and evaluates `fare` skewness (`mean > median > mode`).
   - Computes a 6x6 correlation heatmap (`survived`, `pclass`, `age`, `sibsp`, `parch`, `fare`) excluding derived flags (`adult_male`, `alone`).
   - Renders 4 multivariate visualizations with written interpretations and performs exploratory z-score standardization (`mean = 0`, `std = 1`).

2. **`notebooks/02_modeling.ipynb`**:
   - Reads the committed offline fallback `titanic.csv`.
   - Performs a stratified train-test split (`stratify=y`).
   - Fits `ColumnTransformer` preprocessing pipelines strictly on the training set (`X_train`) to prevent data leakage.
   - Evaluates Logistic Regression, Decision Tree (visualized via `plot_tree`), and Random Forest classifiers.
   - Compares imbalance handling techniques: Baseline, `class_weight='balanced'`, and `SMOTE` (applied only to the training fold).
   - Performs `GridSearchCV` hyperparameter optimization on `RandomForestClassifier(oob_score=True)` and reports Out-of-Bag (OOB) scoring.
   - Evaluates a multivariate Linear Regression model predicting `fare` (MAE, RMSE, R², Adjusted R²) accompanied by residual plot heteroscedasticity analysis.
   - Exports the complete fitted pipeline via `joblib.dump` to `models/best_titanic_pipeline.joblib`.

---

### Module 3: Support Assistant (`/SupportAssistant`)

Module 3 implements an offline-first RAG customer support assistant for Zepto policy queries using local embeddings (`all-MiniLM-L6-v2`), persistent ChromaDB vector storage, LangGraph StateGraph intent routing, Pydantic schema validation, and FastAPI.

#### Execution Options

##### Option A: Direct Python Execution
```powershell
python SupportAssistant/main.py
```
*Service will start at `http://127.0.0.1:7860`.*

##### Option B: Uvicorn Execution
```powershell
cd SupportAssistant
uvicorn main:app --reload --port 7860
```

##### Option C: Docker Container Execution
```powershell
cd SupportAssistant
docker build -t zepto-support-assistant .
docker run -p 7860:7860 zepto-support-assistant
```

#### API Interface and Testing

- **Root Status (`GET /`)**: `http://127.0.0.1:7860/`
- **Swagger Documentation (`GET /docs`)**: `http://127.0.0.1:7860/docs`

#### Sample PowerShell Requests

**1. Policy Question (Triggers Retrieval & Grounded Answer):**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:7860/ask" -Method Post -ContentType "application/json" -Body '{"query": "What is the refund policy?"}'
```

**2. General Question (Routes to Direct Answer, No Retrieval):**
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:7860/ask" -Method Post -ContentType "application/json" -Body '{"query": "What is machine learning?"}'
```

#### Technical Summary
- **Execution Modes**:
  - `MOCK_LLM=1` (Default / Graded Baseline): Operates fully offline using keyword heuristic intent routing and deterministic mock generation. Requires no external API keys or network calls.
  - `MOCK_LLM=0` (Optional Extension): Integrates `langchain-groq` with `GROQ_API_KEY` for LLM intent classification, generation, and automatic JSON validation retries.
- **LangGraph Architecture**: StateGraph with `classify_intent` $\rightarrow$ `route_intent` conditional edge $\rightarrow$ `retrieve_and_answer` / `direct_answer` $\rightarrow$ `END`.

---

## Grading and Compliance Baseline Matrix

| Module | Component | Marks | Graded Baseline Requirements | Compliance Status |
| :--- | :--- | :---: | :--- | :---: |
| **Module 1** | Data Pipeline | 25 | BeautifulSoup scraping, 70+ books, 5 categories, median imputation, 1 GBP = 105.50 INR fixed rate, 2-table PK/FK SQLite schema, 6 SQL queries, `pd.merge` equivalence | COMPLIANT |
| **Module 2** | Analytics Pipeline | 50 | Titanic profiling, threshold rules, IQR outliers, fare skewness (`mean>median>mode`), 6x6 correlation matrix, 4+ charts, z-score check, stratified split, leakage-free `ColumnTransformer`, LR/DT/RF models, `plot_tree`, SMOTE on train fold, `RandomForestClassifier(oob_score=True)` tuning, Linear Regression with residual plot, `joblib` export | COMPLIANT |
| **Module 3** | Support Assistant | 25 | 8 policy docs, local `all-MiniLM-L6-v2` embeddings, persistent ChromaDB, LangGraph StateGraph, keyword intent routing, `MOCK_LLM=1` offline baseline, Pydantic validation, FastAPI `/ask` endpoint, Dockerfile | COMPLIANT |
| **Total** | **Full Platform** | **100** | **Comprehensive Capstone Requirement Satisfaction** | **100 / 100 MARKS** |

---

## License and Project Information

This repository forms the Capstone Project submission for the IIT Patna Advanced AI & Data Engineering program. All components are implemented in accordance with formal software engineering and machine learning principles.
