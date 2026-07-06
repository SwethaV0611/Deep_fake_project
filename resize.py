import cv2

img = cv2.imread("dataset/real/000001.jpg")

img = cv2.resize(img, (128, 128))

cv2.imshow("Resized Image", img)

cv2.waitKey(0)
cv2.destroyAllWindows()