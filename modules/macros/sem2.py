from modules.macros.generic import *
import time

def hover_to_modelirovanie(sock):
    move_mouse_rel(sock, -1000, -1000)
    time.sleep(0.05)
    move_mouse_rel(sock, 50, 0)

def hover_to_param_platform(sock):
    hover_to_modelirovanie(sock)
    l_click(sock)
    move_mouse_rel(sock, 0, 15)

def fill_param_platform(sock, values):
    if len(values) != 61: 
        print("в параметрах платформы должно быть 61 значение, передано " + str(len(values)))
    
    hover_to_param_platform(sock)
    l_click(sock)
    time.sleep(0.01)
    fill_table(sock, values)
    time.sleep(0.01)
    send_key(sock, ['kp_enter'])


def hover_to_system_upr(sock):
    hover_to_modelirovanie(sock)
    l_click(sock)
    time.sleep(0.01) # без этого клик регается на открытие
    move_mouse_rel(sock, 0, 17)

def fill_system_upr(sock, values):
    if len(values) != 16: 
        print("в параметрах СУ должно быть 16 значений, передано " + str(len(values)))
    
    hover_to_system_upr(sock)
    l_click(sock)
    time.sleep(0.01)
    fill_table(sock, values)
    time.sleep(0.01)
    send_key(sock, ['kp_enter'])

def hover_to_trajectory(sock):
    hover_to_modelirovanie(sock)
    l_click(sock)
    time.sleep(0.01) # без этого клик регается на открытие
    move_mouse_rel(sock, 0, 25)

def fill_trajectory(sock, values):
    if len(values) != 5: 
        print("в параметрах траектории должно быть 5 значений, передано " + str(len(values)))
    
    hover_to_trajectory(sock)
    time.sleep(0.01)
    l_click(sock)
    time.sleep(0.01)
    move_mouse_rel(sock, 15, 0)
    # выбор траектории
    if values[0] == 0: move_mouse_rel(sock, 0, 32)
    else: move_mouse_rel(sock, 0, 36)
    
    time.sleep(0.01)
    l_click(sock)
    time.sleep(0.01)
    send_key(sock, ['tab'])
    time.sleep(0.01)
    fill_table(sock, values[1:])
    time.sleep(0.01)
    # send_key(sock, ['kp_enter'])