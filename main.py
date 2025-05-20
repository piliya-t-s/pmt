import subprocess

# Start QEMU process with QMP socket enabled
qemu_process = subprocess.Popen(
[ "qemu-system-i386", 
  "-cdrom", "drives/FD14LIVE.iso",
  "-serial", "unix:/tmp/qemu_serial,server,nowait",
  "-qmp", "unix:/tmp/qmp.sock,server,nowait",
  # "-monitor", "unix:/tmp/qemu-monitor,server,nowait", 
  "-hda", "drives/msdos_tyag", 
  # "-drive", "file=drives/2_sem.IMA,format=raw,if=floppy,index=1",
  # "-boot", "c", 
  "-icount", "shift=7,align=off,sleep=off",
  "-m", "24", 
  "-vga", "std", 
  "-vnc", ":0", 
  "-device", "piix3-usb-uhci", 
  "-device", "usb-mouse",
  # "-snapshot"
  ]
)

while(1):
    pass

import os

directory = 'drives'
files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
print(files)