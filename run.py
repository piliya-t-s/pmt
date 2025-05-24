import socket
import time
from modules.macros.generic import *
from modules.macros.sem2 import *
from modules.eval_graph import *
import subprocess

qemu_process = subprocess.Popen(
[ "qemu-system-i386", 
  # "-cdrom", "drives/FD14LIVE.iso", # installer
  # "-serial", "unix:/tmp/qemu_serial,server,nowait",
  "-qmp", "unix:/tmp/qmp.sock,server,nowait",
  # "-monitor", "unix:/tmp/qemu-monitor,server,nowait", 
  "-hda", "drives/msdos_clean.qcow2", 
  # "-fda", "drives/tyag.IMA",
  "-hdb", "drives/tyag.qcow2",
  "-icount", "shift=7,align=off,sleep=off",
  # "-fda","/drives/cutemouse.IMA",
  "-m", "24", 
  "-vga", "std", 
  "-vnc", ":0", 
  "-device", "piix3-usb-uhci", 
  "-device", "usb-mouse",
  # "-device", "usb-tablet"
  # "-device", "ps2mouse",
  "-incoming", "exec:cat /drives/tyag_vmstate"
  # "-snapshot"
  ]
)
time.sleep(1)  # wait for DOS prompt
sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect('/tmp/qmp.sock')
time.sleep(1)  # wait for DOS prompt
sock.sendall(b'{"execute":"qmp_capabilities"}')
 

output = sock.recv(4096)
print(output.decode())

table_1 = [114.11500000000001, 34.283, -0.521, -0.001, 5.758, 0.705, 0.357, 0.2995, 0.35, 2.328, 2.328, 2.328, 2.328, 2.562, 2.562, 2.562, 2.562, 0.001, 0.001, 0.001, 0.001, 0.314, 0.314, 0.314, 0.314, 0.157, 0.157, 0.157, 0.157, -0.3, 0.3, -0.3, 0.3, -0.79, -0.79, 0.79, 0.79, 0.35, 0.35, 0.35, 0.35, 0.04, 0.04, 0.04, 0.04, 0.2995, 0.2995, 0.2995, 0.2995, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
table_2 = [
    0.9,  # Gb
    0.1,  # Gm
    0.1,  # Go
    0.1,  # Gd
    36,  # Umax
    0.015,  # Tg
    0.08,  # Cm
    1.1,  # Ry
    30,  # n0
    0.08,  # Cl
    0.1,  # Tf
    30,  # Kp
    0,  # Ki
    100,  # Kd
    50,  # Kps
    5  # Kis
]

table_3 = [
    1,
    9,  # Радиус
    0.1,  # Отклонение
    0.75,  # Скорость
    150  # Время
]


fill_param_platform(sock, table_1)
time.sleep(0.05)
fill_system_upr(sock, table_2)
time.sleep(0.05)
fill_trajectory(sock, table_3)
time.sleep(0.05)

make_save(sock, "save1")

screendump(sock, "test2")
