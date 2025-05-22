import socket
import time
from modules.macros.generic import *
from modules.macros.sem2 import *
import subprocess

qemu_process = subprocess.Popen(
[ "qemu-system-i386", 
  # "-cdrom", "drives/FD14LIVE.iso", # installer
  "-serial", "unix:/tmp/qemu_serial,server,nowait",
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


# Read program output
output = sock.recv(4096)
print(output.decode())
send_key(sock, list("test"))    

output = sock.recv(4096)
print(output.decode())

for i in range(61):
    send_key(sock, ["0"])
    send_key(sock, ["dot"])
    send_key(sock, ["2"])
    send_key(sock, ["tab"])
    time.sleep(0.1)


# надо попробовать дрова поставить
send_key(sock, ["right"])
make_save(sock, "1")
load_save(sock, "2")



# 

send_key(sock, ['esc'])
fill_param_platform(sock, [1.234]*61)

fill_system_upr(sock, [1, 2, 3])
fill_trajectory(sock, [0, 11.111, 22.222,33.333,44.444])