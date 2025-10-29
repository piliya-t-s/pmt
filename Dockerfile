FROM debian:bookworm-slim AS builder

RUN apt update
RUN apt install -y --no-install-recommends \
    qemu-system-i386 \
    qemu-system-gui \
    qemu-utils qemu-kvm libvirt-daemon-system virtinst bridge-utils\
    python3 python3-pip novnc websockify

RUN apt install -y --no-install-recommends \
    mtools dosfstools mkisofs\
    socat \ 
    libgl1 \
    # iproute2 \
    && apt clean

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt --break-system-packages

RUN mkdir shared/scrdumps -p
COPY tyagunov_sources tyagunov_sources
COPY drives drives
COPY main.py .
COPY modules modules
COPY start.sh  start.sh

EXPOSE 5900
# automake start.sh executable
CMD ["/start.sh"]
# CMD ["tail", "-f"]