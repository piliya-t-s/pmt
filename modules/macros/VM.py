import time
import subprocess
import os
import socket

class VM:
    def __init__(self, vmstate=None, num=0):
        self._id = os.urandom(2).hex()
        print(self._id + " initialized")

        if vmstate is None:
            self.boot_2_sem(num=num)
        
    def boot_2_sem(self, vmstate=None, num=0):
        
        print(self._id + " creating overlay")
        
        self._overlay_path = "/tmp/" + self._id
        subprocess.run([
        "qemu-img", "create", "-f", "qcow2",
        "-b", "/drives/msdos_clean.qcow2",
        "-F", "qcow2",
        self._overlay_path + "disk"
        ], check=True)

        subprocess.run([
        "qemu-img", "create", "-f", "qcow2",
        "-b", "/drives/tyag.qcow2",
        "-F", "qcow2",
        self._overlay_path + "prog"
        ], check=True)


        print(self._id + " booting")
        qemu_process = subprocess.Popen(
        [ "qemu-system-i386", 
        "-qmp", "unix:/tmp/qmp" + self._id +".sock,server,nowait",
        "-hda", self._overlay_path + "disk", 
        "-hdb", self._overlay_path + "prog",
        "-icount", "shift=7,align=off,sleep=off",
        "-m", "24", 
        "-vga", "std", 
        # "-vnc", ":" + str(num),
        "-vnc", "none",
        "-device", "piix3-usb-uhci", 
        "-device", "usb-mouse",
        "-incoming", "exec:cat /drives/sem2_vm"
        ]
        )

        time.sleep(0.25)  # wait for DOS prompt
        self._socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._socket.connect('/tmp/qmp' + self._id + '.sock')
        time.sleep(0.25)
        self._socket.sendall(b'{"execute":"qmp_capabilities"}')
        self._socket.sendall(b'{ "execute": "cont" }')
        self.l_click()
        self._process = qemu_process
        self._id = self._id

    def stop(self) -> None:
        """stops the vm"""
        
        self._process.terminate()

    def send_key(self, keys):
        """keys - string or array of nums and chars"""

        if type(keys) is str:
            keys= list(keys)
    
        keylist = ""

        for k in keys:
            if type(k) is int:
                keylist = keylist + '{"type": "number", "data":' + str(k) + '},'
            if type(k) is str:
                if k == ".":
                    k = "dot"
                if k == "-":
                    k = "minus"
                if k == ",":
                    k = "comma"
                if k == " ":
                    k = "space"
                if k == "\\":
                    k = "backslash"
                keylist = keylist + '{"type": "qcode", "data": "' + k + '"},'

        msg = '{"execute": "send-key", "arguments": {"keys": [' + keylist[:-1] + ']}}'
        
        # print(msg)
        self._socket.sendall(msg.encode())
        output = self._socket.recv(4096)
        time.sleep(0.02)
        return output.decode()

    def move_mouse_rel(self, x, y):
        msg = '{ "execute": "input-send-event" , "arguments": { "events": [ { "type": "rel", "data" : { "axis": "x", "value" : ' + str(x) + \
        ' } }, { "type": "rel", "data" : { "axis": "y", "value" : ' + str(y) + ' } } ] } }'
        
        self._socket.sendall(msg.encode())
        
        output = self._socket.recv(4096)
        time.sleep(0.05)
        return output.decode()

    def make_save(self, name):
        msg = '{   "execute": "human-monitor-command", "arguments": {     "command-line": "savevm ' + str(name) + '" }}'
        self._socket.sendall(msg.encode())

    def load_save(self, name):
        msg = '{   "execute": "human-monitor-command", "arguments": {     "command-line": "loadvm ' + str(name) + '" }}'
        self._socket.sendall(msg.encode())

    def l_click(self):
        self._socket.sendall(b'{ "execute": "input-send-event", "arguments": { "events": [ { "type": "btn", "data" : { "down": true, "button": "left" } } ] } }')
        self._socket.sendall(b'{ "execute": "input-send-event", "arguments": { "events": [ { "type": "btn","data" : { "down": false, "button": "left" } } ] } }')

        output = self._socket.recv(4096)
        time.sleep(0.02)
        return output.decode()

    def fill_table(self, values):
        for i in values:
            if i is not None:
                self.send_key(str(round(i, 3)))
                time.sleep(0.005 * len(str(i)))
            self.send_key(['tab'])
        
        output = self._socket.recv(4096)
        return output.decode()
            

    def screendump(self, name):
        msg = '{ "execute": "screendump", \
        "arguments": { "filename": "/scrdumps/' + self._id + name + '" } }'
        
        self._socket.sendall(msg.encode())


# save vmstate
# sock.sendall(b'{"execute": "migrate",   "arguments": {     "uri": "exec:cat > /vmstate.dump"}}')

# я могу загружать при запуске системы состояние из файла
# но не могу в него возвращаться используя тот же файл
# поэтому при запуске мне нужно сразу делать внутренний hmp квиксейв
# потому что по ним уже можно загружаться

# с таблетом мышь работает только с дровами 
# но абсолютное значение командой все равно не ставится
# sock.sendall(b'{ "execute": "input-send-event" , "arguments": { "events": [ { "type": "abs", "data" : { "axis": "x", "value" : 0 } }, { "type": "abs", "data" : { "axis": "y", "value" : 0 } } ] } }')

# qemu_process = subprocess.Popen(
# [ "qemu-system-i386", 
#   # "-cdrom", "drives/FD14LIVE.iso", # installer
#   # "-serial", "unix:/tmp/qemu_serial,server,nowait",
#   "-qmp", "unix:/tmp/qmp.sock,server,nowait",
#   # "-monitor", "unix:/tmp/qemu-monitor,server,nowait", 
#   "-hda", "drives/msdos_clean.qcow2", 
#   # "-fda", "drives/tyag.IMA",
#   "-hdb", "drives/tyag.qcow2",
#   "-icount", "shift=7,align=off,sleep=off",
#   # "-fda","/drives/cutemouse.IMA",
#   "-m", "24", 
#   "-vga", "std", 
#   "-vnc", ":0", 
#   "-device", "piix3-usb-uhci", 
#   "-device", "usb-mouse",
#   # "-device", "usb-tablet"
#   # "-device", "ps2mouse",
#   "-incoming", "exec:cat /drives/tyag_vmstate"
#   # "-snapshot"
#   ]
# )