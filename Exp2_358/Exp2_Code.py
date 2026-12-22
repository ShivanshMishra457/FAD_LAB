# Practical 2: Data cleaning with NumPy and Pandas (Titanic)
# install: pip install numpy pandas
import os
import time
import numpy as np
import pandas as pd

URL = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"

pd.set_option("display.width", 100)


def heading(title):
    print("\n" + "-" * 60)
    print(title.upper())
    print("-" * 60)


# 1. Load
if os.path.exists("titanic.csv"):
    df = pd.read_csv("titanic.csv")
else:
    df = pd.read_csv(URL)
    df.to_csv("titanic.csv", index=False)

# 2. Inspect structure
heading("1. First 5 rows")
print(df[["PassengerId", "Survived", "Pclass", "Sex", "Age", "Fare"]].head().to_string(index=False))

heading("2. Structure")
print("Rows:", df.shape[0], " Columns:", df.shape[1])
structure = pd.DataFrame({"Type": df.dtypes.astype(str), "Missing": df.isnull().sum()})
print(structure)
df.info()
print(df.describe())

# 3. Missing values
df["Age"] = df["Age"].fillna(df["Age"].median())            # numeric -> median
df["Embarked"] = df["Embarked"].fillna(df["Embarked"].mode()[0])  # text -> mode
df["Cabin"] = df["Cabin"].fillna("Unknown")

heading("3. Cleaning")
print("Missing values left:", df.isnull().sum().sum())

# 4. Duplicates
print("Duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates()

# 5. Data types
df["Age"] = df["Age"].round().astype(int)
df["Survived"] = df["Survived"].astype(bool)
df["Pclass"] = df["Pclass"].astype("category")
df["Sex"] = df["Sex"].astype("category")
heading("4. Corrected data types")
print(df[["Age", "Survived", "Pclass", "Sex"]].dtypes.to_string())

# 6. Filter
adult_women = df[(df["Sex"] == "female") & (df["Age"] >= 18)]
heading("5. Filter")
print("Adult women:", len(adult_women))

# 7. Sort
heading("6. Top 5 fares")
top = df.sort_values("Fare", ascending=False).head()
print(top[["Name", "Fare"]].to_string(index=False))

# 8. Group and aggregate
summary = df.groupby(["Pclass", "Sex"], observed=True).agg(
    passengers=("PassengerId", "count"),
    survival_rate=("Survived", "mean"),
    avg_age=("Age", "mean"),
    avg_fare=("Fare", "mean"),
)
heading("7. Summary by class and gender")
print(summary.round(2))

# 9. NumPy vectorised vs Python loop (fare + 18% tax)
fares = np.tile(df["Fare"].to_numpy(), 1000)   # repeat to make timing visible

start = time.perf_counter()
loop_result = []
for fare in fares.tolist():
    loop_result.append(fare * 1.18)
loop_time = time.perf_counter() - start

start = time.perf_counter()
vector_result = fares * 1.18
vector_time = time.perf_counter() - start

heading("8. NumPy vs Python loop")
print(f"Loop time:   {loop_time:.5f} s")
print(f"NumPy time:  {vector_time:.5f} s")
print(f"NumPy is about {loop_time / vector_time:.0f}x faster")
print("Same result:", np.allclose(loop_result, vector_result))

df.to_csv("titanic_cleaned.csv", index=False)
print("-" * 60)
