import socket
import time

sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect('/tmp/qmp.sock')
time.sleep(1)  # wait for DOS prompt

sock.sendall(b'{"execute":"qmp_capabilities"}')
time.sleep(1)

# Read program output
output = sock.recv(4096)
print(output.decode())


sock.sendall(b'{"execute": "send-key", "arguments": {"keys": [{"type": "number", "data": 28}]}}')
output = sock.recv(4096)
print(output.decode())

