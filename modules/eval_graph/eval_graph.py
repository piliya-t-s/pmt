import cv2
import numpy as np
import math

def ppm_to_png(src_path, res_path):
    image = cv2.imread(src_path)
    return cv2.imwrite(res_path, image)

def ppm_to_bytes(path) -> bytes:
    img = cv2.imread(path)
    success, encoded_image = cv2.imencode('.png', img)

    if not success:
        return {"error": "Failed to encode image"}
    
    return encoded_image.tobytes()

def get_shape_mask(img, color):
    '''возвращает картинку - маску фигуры цвета color (бгр)'''

    # границы цвета


    res = np.zeros_like(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))

    # маска по цвету

    mask = filter_mask(img, color)
    # # cv2.imshow("contour prev", mask)

    # контур
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    all_points = np.vstack(contours)
    hull = cv2.convexHull(all_points)

    cv2.drawContours(res, [hull],  -1, 255, thickness=-1)

    return res

def filter_mask(img, color):
    diff = np.array(color)/2 + np.array([20, 20, 20])
    mask = cv2.inRange(img, color - diff, color + diff)

    return mask

def get_circle_center(mask):
    """mask - маска контура круга"""
    
    ys, xs = np.where(mask == 255)
    # Самая левая точка (с минимальным x)
    min_x = np.min(xs)
    left_ys = ys[xs == min_x]
    avg_left_y = np.mean(left_ys)
    left_point = (min_x, avg_left_y)

    # Самая правая точка (с максимальным x)
    max_x = np.max(xs)
    right_ys = ys[xs == max_x]
    avg_right_y = np.mean(right_ys)
    # right_point = (max_x, avg_right_y)

    # Самая нижняя точка (с максимальным y)
    max_y = np.max(ys)
    bottom_xs = xs[ys == max_y]
    avg_bottom_x = np.mean(bottom_xs)
    bottom_point = (avg_bottom_x, max_y)


    dot_length = math.sqrt((bottom_point[1] - left_point[1]) ** 2 + (bottom_point[0] - left_point[0]) ** 2)
    alpha = math.atan((bottom_point[0] - left_point[0]) / (bottom_point[1] - left_point[1]))
    radius = (dot_length / (2 * math.cos(alpha)))
    
    return (int(bottom_point[0]), int(bottom_point[1] - radius))

def has_white_in_3x3(img: np.ndarray, x: int, y: int) -> bool:
    """
    Check if any white pixel (value=1) exists in 3x3 neighborhood around (x, y) in binary image.

    Args:
        img: 2D numpy array with binary values (0 or 1)
        x, y: coordinates (column, row)

    Returns:
        True if any white pixel in the 3x3 neighborhood, else False.
    """
    h, w = img.shape
    
    # Define bounds of the 3x3 neighborhood, clamped to image edges
    x1 = max(x - 1, 0)
    y1 = max(y - 1, 0)
    x2 = min(x + 1, w - 1)
    y2 = min(y + 1, h - 1)
    
    # Slice the 3x3 neighborhood
    neighborhood = img[y1:y2+1, x1:x2+1]
    
    # Check if any white pixel present
    return np.any(neighborhood == 255)

def find_end(img, center, max_radius):
    # img = img[20:-20, 20:-20]
    for angle in np.linspace( 1.45*np.pi, -np.pi/2, 100):
        for r in np.linspace(0, max_radius, 500):
            
            x = int(r*np.cos(angle) + center[0])
            y = int(-r*np.sin(angle) + center[1])
            # print(angle, r, x, y)
            # cv2.circle(img, (x, y), 1, 125, -1)
            if x < 0 or y < 0:
                continue
            if has_white_in_3x3(img, x, y):
                cv2.circle(img, (x, y), 5, 255, -1)
                return r, angle
            
    return -1, -1
            
def get_error_mask(img_path):
    '''img_path - путь к картинке скрина выхода'''

    res = 0
    img = cv2.imread(img_path)

    # маска для фигур
    red = np.array([255, 85, 85])
    red = np.flip(red)
    green = np.array([0, 170, 0])
    green = np.flip(green)

    # ищем зеленую окружность
    mask_green = get_shape_mask(img, green)
 
    # находим центр траектории (зеленой окружности)
    _center = get_circle_center(get_shape_mask(img, green)) # центр по факту
    center = _center[0], max(_center[1], 0) # ближайшая точка

    # находим конечную точку траектории
    mask_red = filter_mask(img, red)
    max_rad = int(mask_red.shape[0]*2)
    end = find_end(mask_red, center, max_rad)
    end_x = int(end[0]*np.cos(end[1]) + center[0])
    end_y = int(-end[0]*np.sin(end[1]) + center[1])
   
    # находим начальную точку траектории
    x = center[0] 
    start = int(x), max_rad

    for y in range(center[1], mask_red.shape[0]):
        # y = int(y)
        # print(y)
        if has_white_in_3x3(mask_red, x, y):   
            cv2.circle(img, (x, y), 5, 255, -1)
            start = (x, y)
            break
        else:
            # cv2.circle(mask_red, (x, y), 5, 105, -1)
            pass

    # cv2.imshow("find", mask_red)
    # cv2.waitKey()
    # оставляем только пройденный сектор
    cv2.ellipse(img, center, (max_rad, max_rad), 0, 90, 360-np.rad2deg(end[1]), (50, 50, 50), thickness=cv2.FILLED)
    
    # зеленый контур нужно сделать hullom чтобы закрыть дырки пересечений
    # костыль на случай когда круг обрезался ниже центра
    cv2.circle(img, center, 0, [0, 170, 0], -1)
    mask_green = get_shape_mask(img, green)

    # cv2.imshow("green", mask_green)
    # cv2.waitKey()

    mask_red = filter_mask(img, red)
    cv2.line(mask_red, center, start, 255, 2)
    cv2.line(mask_red, center, (end_x, end_y), 255, 2)
    cv2.circle(mask_red, start, 6, 255, -1)
    cv2.circle(mask_red, (end_x, end_y), 6, 255, -1)
    mask = np.zeros((mask_red.shape[0] + 2, mask_red.shape[1] + 2), dtype=np.uint8)

    
    fill_point = center[0] + 5, center[1] + 10
    # print("\n\ncenter", _center, center, fill_point)
    # cv2.circle(mask_red, fill_point, 6, 125, 2)
    cv2.floodFill(mask_red, mask, fill_point, 255)
    # cv2.imshow("red", mask_red)
    # cv2.waitKey()

    intersection_mask = cv2.bitwise_and(mask_red, mask_green)
    # cv2.imshow("i", intersection_mask)

    # # нормализация относительно площади идеальной траектории

    outer = np.abs(mask_red - intersection_mask)
    inner = np.abs(mask_green - intersection_mask)
    res = outer + inner

    # cv2.imshow("preview", res)
    # cv2.waitKey()
    res = np.sum(res / np.sum(mask_green))
    return res

def is_mostly_black(image_path, threshold=0.9, black_level=10):
    """
    Check if more than `threshold` percent of the image pixels are near black.

    :param image_path: Path to the image file.
    :param threshold: Float between 0 and 1 representing the % of black pixels required.
    :param black_level: Max value for a pixel to be considered black (0–255).
    :return: True if image is mostly black, False otherwise.
    """
    img = cv2.imread(image_path)

    if img is None:
        raise FileNotFoundError(f"Could not load image at: {image_path}")

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Create a binary mask of pixels below the black_level
    black_pixels = gray < black_level

    # Count black pixels
    black_ratio = np.sum(black_pixels) / gray.size

    # print(f"Black pixel ratio: {black_ratio:.2%}")

    return black_ratio > threshold
