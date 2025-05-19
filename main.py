import subprocess

# Start QEMU process with QMP socket enabled
qemu_process = subprocess.Popen(
[ "qemu-system-i386", 
  "-cdrom", "drives/FD14LIVE.iso",
  "-serial", "unix:/tmp/qemu_serial,server,nowait",
  "-qmp", "unix:/tmp/qmp.sock,server,nowait",
  "-monitor", "unix:/tmp/qemu-monitor,server,nowait", 
  "-drive", "file=drives/2_sem.IMA,format=raw,if=floppy", 
  "-boot", "d", 
  "-m", "24", 
  "-vga", "std", 
  "-vnc", ":0", 
  "-device", "piix3-usb-uhci", 
  "-device", "usb-mouse"]
)

while(1):
    pass