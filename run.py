import socket
import time
from modules.prog_macros.generic import *

sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect('/tmp/qmp.sock')
time.sleep(1)  # wait for DOS prompt


sock.sendall(b'{"execute":"qmp_capabilities"}')
time.sleep(1)



# Read program output
output = sock.recv(4096)
print(output.decode())
send_key(sock, list("test"))

output = sock.recv(4096)
print(output.decode())


sock.sendall(b'{ "execute": "input-send-event" , "arguments": { "events": [ { "type": "rel", "data" : { "axis": "x", "value" : 2 } }, { "type": "rel", "data" : { "axis": "y", "value" : 3 } } ] } }')

for i in range(61):
    send_key(sock, ["0"])
    send_key(sock, ["dot"])
    send_key(sock, ["2"])
    send_key(sock, ["tab"])
    time.sleep(0.1)
