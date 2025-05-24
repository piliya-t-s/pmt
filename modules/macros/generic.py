import time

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
            if k == " ":
                k = "space"
            if k == "\\":
                k = "backslash"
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

def make_save(sock, name):
    msg = '{   "execute": "human-monitor-command", "arguments": {     "command-line": "savevm ' + str(name) + '" }}'
    sock.sendall(msg.encode())

def load_save(sock, name):
    msg = '{   "execute": "human-monitor-command", "arguments": {     "command-line": "loadvm ' + str(name) + '" }}'
    sock.sendall(msg.encode())

def l_click(sock):
    sock.sendall(b'{ "execute": "input-send-event", "arguments": { "events": [ { "type": "btn", "data" : { "down": true, "button": "left" } } ] } }')
    sock.sendall(b'{ "execute": "input-send-event", "arguments": { "events": [ { "type": "btn","data" : { "down": false, "button": "left" } } ] } }')

def fill_table(sock, values):
    for i in values:
        send_key(sock, str(round(i, 3)))
        send_key(sock, ['tab'])
        time.sleep(0.005 * len(str(i)))

def screendump(sock, path):
    msg = '{ "execute": "screendump", \
     "arguments": { "filename": "/scrdumps/' + path + '" } }'
    
    sock.sendall(msg.encode())


# save vmstate
# sock.sendall(b'{"execute": "migrate",   "arguments": {     "uri": "exec:cat > /vmstate.dump"}}')

# я могу загружать при запуске системы состояние из файла
# но не могу в него возвращаться используя тот же файл
# поэтому при запуске мне нужно сразу делать внутренний hmp квиксейв
# потому что по ним уже можно загружаться

# с таблетом мышь работает только с дровами 
# но абсолютное значение командой все равно не ставится
# sock.sendall(b'{ "execute": "input-send-event" , "arguments": { "events": [ { "type": "abs", "data" : { "axis": "x", "value" : 0 } }, { "type": "abs", "data" : { "axis": "y", "value" : 0 } } ] } }')
