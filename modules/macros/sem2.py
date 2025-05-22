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
    hover_to_param_platform(sock)
    l_click(sock)
    time.sleep(0.01)
    fill_table(sock, values)
    time.sleep(0.01)
    send_key(sock, ['kp_enter'])

def hover_to_system_upr(sock):
    hover_to_modelirovanie(sock)
    l_click(sock)
    move_mouse_rel(sock, 0, 17)