import time
import subprocess
import os
import socket
import copy
import logging
from pathlib import Path
from typing import Callable
from modules.vm.vmconfig import VMConfig

logger = logging.getLogger(__name__)

class DosVM:
    """общий класс виртуальной машины.
    предоставляет интерфейс для взаимодействия с виртуальной машиной в целом."""

    def __init__(self, conf:VMConfig, vm_id:str=None):
        self.id = vm_id if vm_id else os.urandom(2).hex()
        self._socket_path = "unix:/tmp/qmp" + self.id + ".sock,server,nowait"
        self.config = copy.deepcopy(conf)

        self.base_cmd = [ "qemu-system-i386",
        "-qmp", self._socket_path,
        # "-enable-kvm",
        "-icount", "shift=8,align=off,sleep=off",
        "-m", "24", 
        "-vga", "std", 
        "-device", "piix3-usb-uhci",
        "-boot", "c",
        "-device", "usb-mouse",
        ]

        self.on_stop: Callable = None
        self._socket: socket.socket
        self._process: subprocess.Popen
        self._ws_process: subprocess.Popen
        self.vnc_port: int = None

    def set_stop_callback(self, callback:Callable):
        """callback: Callable to be executed on .stop()"""
        self.on_stop = callback

    def _config_to_args(self, config:VMConfig) -> list:
        """parse VMConfig to qemu cmd"""

        # disk c in place
        args = ["-hda", config.disks[0]]

        # disks
        for disk in config.disks[1:]:
            args += ["-drive",
                        f"file={disk},format=raw,if=ide"]

        # cds
        for cd in config.cds:
            name = Path(cd).name
            args += ["-drive", f"file={cd},id={name},media=cdrom,readonly=on,if=ide"]

        if config.vmstate:
            args += ["-incoming", f"exec: cat {config.vmstate}"]

        return args

    def boot(self, vnc_port:int=None, custom_args:list=None, on_stop:Callable=None) -> 'DosVM':
        """starts vm with custom args specified"""
        self.set_stop_callback(on_stop)

        # run command assembly:
        # boot-specific args
        self.vnc_port = vnc_port if vnc_port else self.vnc_port
        custom_args = custom_args if custom_args else []

        if self.vnc_port:
            custom_args += ["-vnc", "0.0.0.0:" + str(self.vnc_port - 5900)]
        else:
            custom_args += ["-display", "none"]

        # config args
        if self.config:
            config_args = self._config_to_args(self.config)
        else:
            config_args = None

        # base args + boot-specific + config based args assembled
        cmd = self.base_cmd + config_args + custom_args
        
        # start
        try:
            logger.debug("VM %s booting with %s", self.id, str(cmd))
            self._process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL) # pylint: disable=consider-using-with

            # wait to catch if it breaks
            time.sleep(0.2)
            if self._process.poll():
                code = self._process.returncode
                self.stop()
                raise OSError(f"""QEMU probably exited with an error, code: {code}""")
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            logger.error('Error booting a VM %s: %s', self.id, str(e), exc_info=True)
            return None

        time.sleep(0.15)
        self._socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) # pylint: disable=no-member
        self._socket.connect('/tmp/qmp' + self.id + '.sock')
        time.sleep(0.15)
        self._socket.sendall(b'{"execute":"qmp_capabilities"}')
        self._socket.sendall(b'{"execute":"cont"}')
        self.l_click()

        # START WS VNC
        if self.vnc_port:
            cmd = [
                "websockify",
                "-v",
                f"0.0.0.0:{self.vnc_port+100}",           # WebSocket listen port
                f"127.0.0.1:{self.vnc_port}"  # VNC server target
            ]
        self._ws_process = subprocess.Popen(cmd)
        return self

    def stop(self) -> None:
        """stops the vm"""
        try:
            if callable(self.on_stop):
                self.on_stop(self)
        except Exception as e: # pylint: disable=broad-exception-caught
            logger.warning("error executing a callback: %s", str(e), exc_info=True)

        # можно добавить свой эксепшн

        if self._process.poll() is None:
            self._process.terminate()
        
        if self._ws_process.poll() is None:
            self._ws_process.terminate()

        self.vnc_port = None
        self._process = None

    def send_key(self, keys) -> None:
        """keys - строка или list строк.
        строка автоматически разбивается на list букв.
        в listе можно использовать ключевые слова (например kp_enter),
        при разделении строки, только специальные символы
        адаптируются под соотвествующие кейворды (не все)"""

        if isinstance(keys, str):
            keys = list(keys)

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

    def make_save(self, name:str):
        """делает quick-save с названием name, 
        сохраняет полное состояние виртуальной машины.
        не работает если на виртуалке есть не отмонтированные флоппи диски"""

        msg = '{   "execute": "human-monitor-command", \
                "arguments": { "command-line": "savevm ' + name + '" }}'
        self._socket.sendall(msg.encode())

    def load_save(self, name:str):
        """загружает quick-save с названием name.
        не работает если на виртуалке есть не отмонтированные флоппи диски"""

        msg = '{   "execute": "human-monitor-command", \
                "arguments": { "command-line": "loadvm ' + name + '" }}'
        self._socket.sendall(msg.encode())

    def save_to_file(self, path:str):
        """creates a save state in a file on path, loadable on boot. 
        notice that loading a save only works for machines with the same config"""

        msg = '{ "execute": "migrate", \
        "arguments": { \
        "uri": "exec:cat > ' + path + '"\
        }}'

        self._socket.sendall(msg.encode())
        time.sleep(0.1)
        self._socket.sendall(b'{ "execute": "cont" }')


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

    # def fill_table(self, values):
    #     """ заполняет таблицу.
    #     для каждого значения values: ввод, tab"""

    #     for i in values:
    #         if i is not None:
    #             self.send_key(str(round(i, 3)))
    #             time.sleep(0.005 * len(str(i)))
    #         self.send_key(['tab'])
    #     # output = self._socket.recv(4096)
    #     # return output.decode()

    def screendump(self, filepath:str):
        "сохраняет скриншот в path"

        msg = '{ "execute": "screendump", \
        "arguments": { "filename": "' + filepath + '" } }'

        self._socket.sendall(msg.encode())

    def mount_cd_rom(self, path:str):
        """mounts image (iso) on `path` under the id=filename"""
        name = Path(path).name
        msg = '{ \
                "execute": "blockdev-change-medium", \
                "arguments": { \
                    "id": "' + name + '", \
                    "filename": "' + path + '", \
                    "format": "raw" \
                } \
                }'
        self._socket.sendall(msg.encode())


    def eject_floppy(self):
        "ejects floppy0 drive"
        msg = '{ \
                "execute": "eject", \
                "arguments": { \
                    "device": "floppy0", \
                    "force": true \
                } \
                }'

        self._socket.sendall(msg.encode())

    def _read_socket(self):
        output = self._socket.recv(4096)
        return output.decode()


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

#  qemu-system-i386 -hda /drives/msdos_clean.qcow2 -hdb /drives/tyag.qcow2 -vga std -vnc 0.0.0.0:0 -qmp unix:/tmp/qmp.sock
