import cv2
import numpy as np

def get_shape_mask(img, color):
    '''возвращает картинку - маску фигуры цвета color (бгр)'''
    # границы цвета
    diff = np.array(color)/2 + np.array([20, 20, 20])
    # print(diff)

    res = np.zeros_like(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))

    # маска по цвету
    mask = cv2.inRange(img, color - diff, color + diff)

    # cv2.imshow("contour prev", mask)
    # cv2.waitKey()

    # контур
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    all_points = np.vstack(contours)
    hull = cv2.convexHull(all_points)

    cv2.drawContours(res, [hull],  -1, 255, thickness=-1)


    return res


def get_error_mask(img_path):
    '''img - картинка скрин выхода'''
    res = 0

    img = cv2.imread(img_path)
    # маска для траектории
    red = np.array([255,
                    85,
                    85])
    red = np.flip(red)

    green = np.array([0,
                    170,
                    0])
    green = np.flip(green)

    mask_red = get_shape_mask(img, red)
    mask_green = get_shape_mask(img, green)

    intersection_mask = cv2.bitwise_and(mask_red, mask_green)

    res = np.abs(mask_red-intersection_mask)
    cv2.imshow("preview", res )
    cv2.waitKey()

    return res

