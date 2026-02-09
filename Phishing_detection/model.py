import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
import pickle

# Sample dataset (you can replace with real dataset later)
data = {
    'url_length': [20, 80, 45, 90, 30, 100],
    'has_at': [0, 1, 0, 1, 0, 1],
    'has_https': [1, 0, 1, 0, 1, 0],
    'label': [0, 1, 0, 1, 0, 1]  # 0 = Legit, 1 = Phishing
}

df = pd.DataFrame(data)

X = df[['url_length', 'has_at', 'has_https']]
y = df['label']

model = LogisticRegression()
model.fit(X, y)

pickle.dump(model, open("phishing_model.pkl", "wb"))

print("ML Model trained and saved")
