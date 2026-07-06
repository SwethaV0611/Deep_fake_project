import cv2
import joblib

model = joblib.load("model.pkl")

img = cv2.imread("test1.jpg",0)

img = cv2.resize(img,(64,64))

img = img.flatten().reshape(1,-1)

result = model.predict(img)

if result[0] == 1:
    print("REAL IMAGE")
else:
    print("FAKE IMAGE")