FROM debian:bookworm AS builder

RUN apt update && apt install -y \
    qemu-system-x86 \
    python3 python3-pip \
    # socat \
    iproute2\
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