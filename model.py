from sklearn.linear_model import LogisticRegression
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib

seed = 42

campaigns = pd.read_csv("campaigns.csv")
users = pd.read_csv("users.csv")
ads = pd.read_csv("ads.csv")
ad_events = pd.read_csv("ad_events.csv")

X = df[['user_gender','age_group','ad_platform','gender_match',
        'age_match','hour','ad_type','interaction_score']]
y = df[['target_match']]

X = X.fillna({
    'user_gender': 'Unknown',
    'age_group': 'Unknown',
    'ad_platform': 'Unknown',
    'gender_match': 0,
    'age_match': 0,
    'hour': df['hour'].median(),
    'ad_type': 'Unknown',
    'interaction_score': df['interaction_score'].median(),
})

X = pd.get_dummies(X)

joblib.dump(list(X.columns), "logreg_features.pkl")

df = (ad_events
      .merge(users, on='user_id', how='left')
      .merge(ads, on='ad_id', how='left')
      .merge(campaigns, on='campaign_id', how='left'))

df['target_match'] = 'Impression'
df.loc[
    ((df['user_gender'] == df['target_gender']) |
     (df['target_gender'] == 'All') |
     (df['age_group'] == df['target_age_group']) |
     (df['target_age_group'] == 'All')),
    'target_match'
] = 'Match'

df['gender_match'] = (df['user_gender'] == df['target_gender']).astype(int)
df['age_match'] = (df['age_group'] == df['target_age_group']).astype(int)
df['hour'] = df['time_of_day'].map({'Morning':1,'Afternoon':2,'Evening':3,'Night':4})
df['interaction_score'] = df['event_type'].map({'Impression':1,'View':2,'Like':3,'Click':4})

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=seed, stratify=y
)

model = LogisticRegression(max_iter=1000)  
model.fit(X_train, y_train)

predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)

print(f"Model Accuracy: {accuracy}")

joblib.dump(model, "model_logreg.sav")

print("Model saved as model_logreg.sav")