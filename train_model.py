import cv2
import os
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
import joblib

X = []
y = []

for file in os.listdir("dataset/real"):
    path = os.path.join("dataset/real", file)

    img = cv2.imread(path, 0)

    img = cv2.resize(img, (64,64))

    X.append(img.flatten())

    y.append(1)

for file in os.listdir("dataset/fake"):
    path = os.path.join("dataset/fake", file)

    img = cv2.imread(path, 0)

    img = cv2.resize(img, (64,64))

    X.append(img.flatten())

    y.append(0)

X = np.array(X)
y = np.array(y)

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42
)

model = SVC(kernel='linear')

model.fit(X_train, y_train)

pred = model.predict(X_test)

acc = accuracy_score(y_test, pred)

print("Accuracy:", acc*100)

joblib.dump(model, "model.pkl")

print("Model Saved")