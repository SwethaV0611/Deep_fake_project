import cv2

img = cv2.imread("dataset/real/000001.jpg")

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

equal = cv2.equalizeHist(gray)

cv2.imshow("Histogram Equalization", equal)

cv2.waitKey(0)
cv2.destroyAllWindows()