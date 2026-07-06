import cv2

img = cv2.imread("dataset/real/000001.jpg")

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

blur = cv2.GaussianBlur(gray, (5,5), 0)

cv2.imshow("Noise Removed", blur)

cv2.waitKey(0)
cv2.destroyAllWindows()