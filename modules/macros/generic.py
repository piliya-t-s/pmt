def send_key(sock, keys):
    """ keys - string or array of nums and chars"""


    if type(keys) is str:
        keys= list(keys)
  
    keylist = ""

    for k in keys:
        if type(k) is int:
            keylist = keylist + '{"type": "number", "data":' + str(k) + '},'
        if type(k) is str:
            if k == ".":
                k = "dot"
            if k == ",":
                k = "comma"
            keylist = keylist + '{"type": "qcode", "data": "' + k + '"},'
    msg = '{"execute": "send-key", "arguments": {"keys": [' + keylist[:-1] + ']}}'
    
    # print(msg)
    sock.sendall(msg.encode())

    return msg

def move_mouse_rel(sock, x, y):
    msg = '{ "execute": "input-send-event" , "arguments": { "events": [ { "type": "rel", "data" : { "axis": "x", "value" : ' + str(x) + \
    ' } }, { "type": "rel", "data" : { "axis": "y", "value" : ' + str(y) + ' } } ] } }'

    sock.sendall(msg.encode())

    return msg

# MOVE TO AUTOEXEC LATER
def start_prog(sock):
    send_key(sock, ["b"])
    send_key(sock, ["shift", "semicolon"])
    send_key(sock, [28])
    send_key(sock, "tl.bat")
    send_key(sock, [28])

def make_save(sock, name):
    sock.sendall(b'{   "execute": "human-monitor-command", "arguments": {     "command-line": "savevm ' + name + '" }}')

def load_save(sock, name):
    sock.sendall(b'{   "execute": "human-monitor-command", "arguments": {     "command-line": "loadvm ' + name + '" }}')