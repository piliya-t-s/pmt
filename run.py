import socket
import time
from modules.macros.generic import *

sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
sock.connect('/tmp/qmp.sock')
time.sleep(1)  # wait for DOS prompt


sock.sendall(b'{"execute":"qmp_capabilities"}')
# time.sleep(1)



# Read program output
output = sock.recv(4096)
print(output.decode())
send_key(sock, list("test"))    

output = sock.recv(4096)
print(output.decode())

for i in range(61):
    send_key(sock, ["0"])
    send_key(sock, ["dot"])
    send_key(sock, ["2"])
    send_key(sock, ["tab"])
    time.sleep(0.1)

sock.sendall(b'{ "execute": "input-send-event" , "arguments": { "console": 0, "events": [ { "type": "abs", "data" : { "axis": "x", "value" : 400 } }, { "type": "abs", "data" : { "axis": "y", "value" : 400 } } ] } }')



make_save(sock, "1")
load_save(sock, "2")