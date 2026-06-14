import cv2
import os

# load image
image_path = "input.jpg"

if not os.path.exists(image_path):
    print(f"File not found: {image_path}")
    exit()

img = cv2.imread(image_path)

if img is None:
    print("Couldn't read the image.")
    exit()

print(f"Loaded: {image_path} | shape: {img.shape}")

# clone the original so we can reset
original = img.copy()

# --- preset filters ---

# sepia filter
def apply_sepia(image):
    # sepia matrix transformation
    img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    sepia_matrix = [
        [0.393, 0.769, 0.189],
        [0.349, 0.686, 0.168],
        [0.272, 0.534, 0.131]
    ]
    sepia = cv2.transform(img_rgb.astype('float32'), cv2.Mat(sepia_matrix))
    sepia = cv2.convertScaleAbs(sepia)
    return cv2.cvtColor(sepia, cv2.COLOR_RGB2BGR)

# invert colors
def apply_invert(image):
    return cv2.bitwise_not(image)

# warm filter (boost red & yellow tones)
def apply_warm(image):
    b, g, r = cv2.split(image)
    r = cv2.add(r, 30)
    g = cv2.add(g, 10)
    return cv2.merge([b, g, r])

# cool filter (boost blue tones)
def apply_cool(image):
    b, g, r = cv2.split(image)
    b = cv2.add(b, 30)
    g = cv2.subtract(g, 10)
    return cv2.merge([b, g, r])

# save presets
cv2.imwrite("output_sepia.jpg", apply_sepia(img))
cv2.imwrite("output_invert.jpg", apply_invert(img))
cv2.imwrite("output_warm.jpg", apply_warm(img))
cv2.imwrite("output_cool.jpg", apply_cool(img))

print("Saved presets: sepia, invert, warm, cool.")

# --- interactive color channel tuner ---
# use trackbars to tweak R, G, B, brightness, and contrast live

cv2.namedWindow("Color Filter Tuner")

# trackbar callbacks (do nothing, we poll the values)
def nothing(x):
    pass

cv2.createTrackbar("Red +/-", "Color Filter Tuner", 0, 100, nothing)
cv2.createTrackbar("Green +/-", "Color Filter Tuner", 0, 100, nothing)
cv2.createTrackbar("Blue +/-", "Color Filter Tuner", 0, 100, nothing)
cv2.createTrackbar("Brightness", "Color Filter Tuner", 0, 100, nothing)
cv2.createTrackbar("Contrast", "Color Filter Tuner", 50, 100, nothing)  # default mid

print("\n--- Controls ---")
print("Trackbars: Red, Green, Blue, Brightness, Contrast")
print("Keys: r=reset, s=save, ESC=exit")
print("Tweak the sliders to see live changes!\n")

while True:
    # read trackbar values
    r_shift = cv2.getTrackbarPos("Red +/-", "Color Filter Tuner") - 50    # -50 to +50
    g_shift = cv2.getTrackbarPos("Green +/-", "Color Filter Tuner") - 50
    b_shift = cv2.getTrackbarPos("Blue +/-", "Color Filter Tuner") - 50
    brightness = cv2.getTrackbarPos("Brightness", "Color Filter Tuner") - 50  # -50 to +50
    contrast = cv2.getTrackbarPos("Contrast", "Color Filter Tuner") / 50.0  # 0.0 to 2.0

    # start from the original each frame
    result = original.copy()

    # split channels, adjust each
    b, g, r = cv2.split(result)
    r = cv2.convertScaleAbs(r, alpha=1.0, beta=r_shift)
    g = cv2.convertScaleAbs(g, alpha=1.0, beta=g_shift)
    b = cv2.convertScaleAbs(b, alpha=1.0, beta=b_shift)
    result = cv2.merge([b, g, r])

    # apply brightness
    result = cv2.convertScaleAbs(result, alpha=1.0, beta=brightness)

    # apply contrast
    result = cv2.convertScaleAbs(result, alpha=contrast, beta=0)

    cv2.imshow("Color Filter Tuner", result)

    key = cv2.waitKey(30) & 0xFF

    if key == 27:  # ESC
        break
    elif key == ord('r'):  # reset trackbars
        cv2.setTrackbarPos("Red +/-", "Color Filter Tuner", 0)
        cv2.setTrackbarPos("Green +/-", "Color Filter Tuner", 0)
        cv2.setTrackbarPos("Blue +/-", "Color Filter Tuner", 0)
        cv2.setTrackbarPos("Brightness", "Color Filter Tuner", 0)
        cv2.setTrackbarPos("Contrast", "Color Filter Tuner", 50)
        print("Reset!")
    elif key == ord('s'):  # save current view
        cv2.imwrite("output_tuned.jpg", result)
        print("Saved: output_tuned.jpg")

cv2.destroyAllWindows()
print("Done.")
