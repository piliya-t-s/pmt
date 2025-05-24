FROM debian:bookworm AS builder

RUN apt update && apt install -y \
    qemu-system-x86 \
    python3 python3-pip \
    socat \
    && apt clean

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt --break-system-packages
RUN mkdir scrdumps

COPY tyagunov_sources tyagunov_sources
COPY drives drives
COPY main.py .
COPY run.py .
COPY modules modules

EXPOSE 5900

CMD ["python3", "main.py"]

# qemu-system-i386 \
#   -cdrom FD14LIVE.iso \
#   -qmp unix:/tmp/qmp.sock,server,nowait \
#   -monitor unix:/tmp/qemu-monitor,server,nowait \
#   -drive file=tyagunov/test.IMA,format=raw,if=floppy \
#   -boot d \
#   -m 24 \
#   -vga std \
#   -vnc :0 \
#   -device piix3-usb-uhci \
#   -device usb-mouse
