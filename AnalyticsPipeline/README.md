# Analytics Pipeline

## Overview

The Analytics Pipeline module delivers an end-to-end statistical data profiling, machine learning classification, regression analysis, and model serialization workflow on tabular data (Titanic dataset). The pipeline spans exploratory data analysis, data hygiene, feature engineering, imbalance mitigation, hyperparameter optimization, multivariate modeling, diagnostic evaluation, and pipeline persistence for downstream inference.

## Core Technologies

- Programming Language: Python 3.11+
- Data Analysis & Transformation: Pandas, NumPy
- Data Visualization: Seaborn, Matplotlib
- Machine Learning & Analytics: Scikit-Learn, Imbalanced-Learn (SMOTE)
- Model Serialization: Joblib

## Technical Components and Architecture

### Exploratory Data Analysis and Profiling

- Comprehensive statistical profiling of continuous and categorical attributes.
- Missing-value pattern analysis and systemic missingness diagnostics.
- Outlier detection and bound identification using Interquartile Range (IQR) metrics.
- Univariate distribution analysis alongside bivariate and multivariate correlation matrix computation to identify key predictive signals.

### Data Preprocessing and Leakage Prevention

- Stratified train-test partitioning (80/20 train-test ratio) preserving target class distributions across data splits.
- Ingestion and preprocessing isolation: all transformers (imputers, encoders, scalers) are fitted exclusively on the training subset to prevent data leakage into validation/test evaluation steps.
- ColumnTransformer pipeline integration:
  - Numerical features: Median imputation followed by Standard Scaling.
  - Categorical features: Most-frequent missing value imputation followed by One-Hot Encoding.

### Predictive Classification Modeling

- Comparative modeling across linear, tree-based, and ensemble architectures:
  - Logistic Regression
  - Decision Tree Classifier
  - Random Forest Classifier
- Model performance scoring using Precision, Recall, F1-Score, Overall Accuracy, and ROC-AUC curve analysis.

### Class Imbalance Mitigation

- Comparative analysis of class distribution balancing techniques:
  - Cost-sensitive learning via class weighting (`class_weight='balanced'`).
  - Synthetic data generation via Synthetic Minority Over-sampling Technique (SMOTE).
- Performance impact comparison on minority class recall and overall ROC-AUC metrics.

### Optimization and Hyperparameter Tuning

- Exhaustive parameter space search using `GridSearchCV` paired with stratified K-Fold cross-validation.
- Ensemble validation using Out-of-Bag (OOB) scoring for Random Forest models to assess out-of-fold generalization error.

### Regression Analysis and Residual Diagnostics

- Multivariate Linear Regression implementation to model continuous targets (ticket fare values).
- Evaluation using regression metrics: Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and R-squared coefficient of determination.
- Residual analysis including error distribution checking, homoscedasticity evaluation, and residual plotting.

### Pipeline Serialization and Deployment

- Encapsulation of complete preprocessing chains and the optimized estimator inside a unified Scikit-Learn `Pipeline`.
- Binary artifact serialization via `Joblib` to produce a standalone model artifact (`best_titanic_pipeline.joblib`) ready for raw input prediction in production environments.
