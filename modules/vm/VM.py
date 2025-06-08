import time
import subprocess
import os
import socket
import threading

class VM:
    """общий класс виртуальной машины.
    предоставляет интерфейс для пользовательской работы с виртуальной машиной в целом"""

    def __init__(self, vm_id=None):
        if vm_id is None:
            self.id = os.urandom(2).hex()
        else:
            self.id = vm_id

        self._vnc_port = None
        self._socket: socket.socket
        self._process: subprocess.Popen

        print(self.id + " initialized")

    def create_overlay(self, source:str, dest:str, file_lock:threading.Lock) -> None:
        """подготавливает копию исходных файлов программ"""

        with file_lock:
            subprocess.run([
                "qemu-img", "create", "-f", "qcow2",
                "-b", source,
                "-F", "qcow2", dest
            ], check=True)

    def boot(self, disk_path:str, prog_path:str, vmstate:str=None, port:int=None) -> None:
        """boots the vm"""

        if port is None:
            self._vnc_port = "none"
        else:
            self._vnc_port = str(port)

        qemu_config = [ "qemu-system-i386", 
        "-qmp", "unix:/tmp/qmp" + self.id +".sock,server,nowait",
        "-hda", disk_path, 
        "-hdb", prog_path,
        "-icount", "shift=7,align=off,sleep=off",
        "-m", "24", 
        "-vga", "std", 
        "-device", "piix3-usb-uhci", 
        "-device", "usb-mouse",
        ]

        if vmstate is not None:
            qemu_config += ["-incoming", vmstate]

        port_aligned = int(self._vnc_port)-5900
        qemu_config += ["-vnc", "0.0.0.0:" + str(port_aligned)]

        print(self.id + " booting as " + str(qemu_config))
        qemu_process = subprocess.Popen(qemu_config)

        time.sleep(0.25)  # wait for DOS prompt
        self._socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) # pylint: disable=no-member
        self._socket.connect('/tmp/qmp' + self.id + '.sock')
        time.sleep(0.25)
        self._socket.sendall(b'{"execute":"qmp_capabilities"}')
        self._socket.sendall(b'{ "execute": "cont" }')
        self.l_click()
        self._process = qemu_process


    def stop(self) -> None:
        """stops the vm"""

        try:
            self._process.terminate()
        except Exception as e:
            print("Error stopping vm: ", str(e))

    def send_key(self, keys) -> None:
        """keys - строка или list строк.
        строка автоматически разбивается на list букв.
        в listе можно использовать ключевые слова (например kp_enter),
        при разделении строки, только специальные символы
        адаптируются под соотвествующие кейворды"""

        if isinstance(keys, str):
            keys= list(keys)

        keylist = ""
        for k in keys:
            # преобразование в кейворды
            if isinstance(k, int):
                keylist = keylist + '{"type": "number", "data":' + str(k) + '},'
            if isinstance(k, str):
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
        # output = self._socket.recv(4096)
        # time.sleep(0.02)
        # return output.decode()

    def move_mouse_rel(self, x, y):
        """передвигает мышь на x, y относительно предыдущего положения"""

        msg = '{ "execute": "input-send-event" , "arguments": \
                { "events": [ { "type": "rel", "data" : { "axis": "x", "value" : ' + str(x) + \
                ' } }, { "type": "rel", "data" : { "axis": "y", "value" : ' + str(y) + ' } } ] } }'

        self._socket.sendall(msg.encode())

        # output = self._socket.recv(4096)
        # time.sleep(0.05)
        # return output.decode()

    def make_save(self, name):
        """делает quick-save с названием name, 
        сохраняет полное состояние виртуальной машины"""

        msg = '{   "execute": "human-monitor-command", \
                "arguments": { "command-line": "savevm ' + str(name) + '" }}'
        self._socket.sendall(msg.encode())

    def load_save(self, name):
        """загружает quick-save с названием name"""

        msg = '{   "execute": "human-monitor-command", \
                "arguments": { "command-line": "loadvm ' + str(name) + '" }}'
        self._socket.sendall(msg.encode())

    def l_click(self):
        """нажимает ЛКМ"""

        self._socket.sendall(b'{ "execute": "input-send-event", "arguments": \
                            { "events": [ { "type": "btn", "data": \
                            { "down": true, "button": "left" } } ] } }')

        self._socket.sendall(b'{ "execute": "input-send-event", "arguments": \
                            { "events": [ { "type": "btn","data": \
                            { "down": false, "button": "left" } } ] } }')

        # output = self._socket.recv(4096)
        # time.sleep(0.02)
        # return output.decode()

    def fill_table(self, values):
        """ заполняет таблицу.
        для каждого значения values: ввод, tab"""

        for i in values:
            if i is not None:
                self.send_key(str(round(i, 3)))
                time.sleep(0.005 * len(str(i)))
            self.send_key(['tab'])
        # output = self._socket.recv(4096)
        # return output.decode()

    def screendump(self, name):
        msg = '{ "execute": "screendump", \
        "arguments": { "filename": "/scrdumps/' + self.id + name + '" } }'
        
        self._socket.sendall(msg.encode())


# в многопотоке почему то не работает с ожиданием сокет вывода

# save vmstate
# sock.sendall(b'{"execute": "migrate",   "arguments": {     "uri": "exec:cat > /vmstate.dump"}}')

# я могу загружать при запуске системы состояние из файла
# но не могу в него возвращаться используя тот же файл
# поэтому при запуске мне нужно сразу делать внутренний hmp квиксейв
# потому что по ним уже можно загружаться

# с таблетом мышь работает только с дровами 
# но абсолютное значение командой все равно не ставится
# sock.sendall(b'{ "execute": "input-send-event" , "arguments": { "events": [ { "type": "abs", "data" : { "axis": "x", "value" : 0 } }, { "type": "abs", "data" : { "axis": "y", "value" : 0 } } ] } }')

#  "qemu-system-i386 -hda /drives/msdos_clean.qcow2 -hdb /drives/tyag.qcow2 -vga std -vnc 0.0.0.0:0" 

  