# Dataset Directory

Place the raw dataset file `application_train.csv` inside this directory:

```
dataset/application_train.csv
```

## Dataset Overview

- **File**: `application_train.csv` (Home Credit Default Risk application dataset)
- **Records**: 307,511 loan applications
- **Features**: 122 columns (`SK_ID_CURR` primary key, `TARGET` binary outcome, and 120 applicant/loan/credit attributes)
- **Target Variable (`TARGET`)**:
  - `0` = No recorded payment difficulty (282,686 applications; 91.93%)
  - `1` = Payment difficulty recorded (24,825 applications; 8.07%)

## Note on Version Control

Large `.csv` files inside `dataset/` are ignored by `.gitignore` so they are not accidentally pushed to GitHub. Keep the original `application_train.csv` untouched (read-only); all cleaned outputs are saved separately as `dataset/application_train_cleaned.csv` and `powerbi/dashboard_data/*.csv`.

## Obtaining the Dataset

If you are cloning this repository without the dataset file, download `application_train.csv` from the Home Credit Default Risk dataset on Kaggle (`home-credit-default-risk`) and copy it into `dataset/application_train.csv`.
