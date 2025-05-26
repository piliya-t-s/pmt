import cv2
import numpy as np
import math

def get_shape_mask(img, color):
    '''возвращает картинку - маску фигуры цвета color (бгр)'''

    # границы цвета
    diff = np.array(color)/2 + np.array([20, 20, 20])

    res = np.zeros_like(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))

    # маска по цвету
    mask = cv2.inRange(img, color - diff, color + diff)

    # cv2.imshow("contour prev", mask)

    # контур
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    all_points = np.vstack(contours)
    hull = cv2.convexHull(all_points)

    cv2.drawContours(res, [hull],  -1, 255, thickness=-1)

    return res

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


def get_error_mask(img_path):
    '''img_path - путь к картинке скрина выхода'''
    res = 0

    img = cv2.imread(img_path)
    # маска для траектории
    red = np.array([255, 85, 85])
    red = np.flip(red)

    green = np.array([0, 170, 0])
    green = np.flip(green)


    mask_green = get_shape_mask(img, green)
    # cv2.imshow("grn", mask_green)

    x, y = get_circle_center(mask_green)
    
    # костыль на случай когда круг замкнулся ниже центра
    cv2.circle(img, (x, max(0, y)), 12, [0, 170, 0], -1)


    # в центр траектории ставится красная точка 
    # чтобы правильнее считалась ошибка по площади отклонения
    cv2.circle(img, (x, max(0, y)), 8, (85, 85, 255), -1)

    # cv2.imshow("tst", img)


    mask_green = get_shape_mask(img, green)
    mask_red = get_shape_mask(img, red)
    intersection_mask = cv2.bitwise_and(mask_red, mask_green)

    # нормализация относительно площади идеальной траектории
    res = np.sum(np.abs(mask_red - intersection_mask)) / np.sum(mask_green)
    # cv2.imshow("preview", np.abs(mask_red - intersection_mask))
    cv2.waitKey()
    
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


# res = get_error_mask(r"C:\Users\admin\PycharmProjects\genetyaga\modules\eval_graph\test.png")
# res = get_error_mask(r"modules\eval_graph\test4.png")
# res = get_error_mask(r"C:\Users\admin\PycharmProjects\genetyaga\modules\eval_graph\test.png")
