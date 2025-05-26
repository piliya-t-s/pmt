FROM debian:bookworm AS builder

RUN apt update && apt install -y \
    qemu-system-x86 \
    python3 python3-pip \
    socat \
    && apt clean

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt --break-system-packages


# node install
# RUN apt-get install -y \
#     curl \
#     ca-certificates \
#     gnupg \
#     && rm -rf /var/lib/apt/lists/*

# # Add NodeSource GPG key
# RUN mkdir -p /etc/apt/keyrings && \
#     curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | \
#     gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg

# # Add NodeSource repository
# RUN echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_20.x nodistro main" \
#     > /etc/apt/sources.list.d/nodesource.list

# # Install Node.js
# RUN apt-get update && apt-get install -y nodejs


RUN mkdir scrdumps
COPY tyagunov_sources tyagunov_sources
COPY drives drives
COPY main.py .
COPY run.py .
COPY modules modules
COPY web web
COPY start.sh  start.sh
EXPOSE 5900

CMD ["/start.sh"]
# CMD ["tail", "-f"]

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
