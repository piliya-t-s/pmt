FROM debian:bookworm-slim AS builder

RUN apt update
RUN apt install -y --no-install-recommends \
    qemu-system-i386 \
    qemu-system-gui \
    qemu-utils \
    python3 python3-pip

RUN apt install -y --no-install-recommends \
    mtools dosfstools mkisofs\
    socat \ 
    libgl1 \
    # iproute2 \
    && apt clean

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt --break-system-packages

RUN mkdir scrdumps
COPY tyagunov_sources tyagunov_sources
COPY drives drives
COPY main.py .
COPY modules modules
COPY web web
COPY start.sh  start.sh
EXPOSE 5900

CMD ["/start.sh"]
# CMD ["tail", "-f"]