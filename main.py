import subprocess

# Start QEMU process with QMP socket enabled
qemu_process = subprocess.Popen(
[ "qemu-system-i386", 
  # "-cdrom", "drives/FD14LIVE.iso", # installer
  "-serial", "unix:/tmp/qemu_serial,server,nowait",
  "-qmp", "unix:/tmp/qmp.sock,server,nowait",
  # "-monitor", "unix:/tmp/qemu-monitor,server,nowait", 
  "-hda", "drives/msdos_clean.qcow2", 
  # "-fda", "drives/tyag.IMA",
  "-hdb", "drives/tyag.qcow2",
  # "-boot", "c", 
  "-icount", "shift=7,align=off,sleep=off",
  "-m", "24", 
  "-vga", "std", 
  "-vnc", ":0", 
  "-device", "piix3-usb-uhci", 
  # "-device", "usb-mouse",
  "-device", "usb-tablet",
  "-incoming", "exec:cat /drives/tyag_vmstate"
  # "-snapshot"
  ]
)

# почему то ему нужно постоянное 
# присутствие проги на флоппике
# даже если его перенести на бут диск


while(1):
    pass

