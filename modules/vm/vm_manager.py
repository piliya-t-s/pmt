import threading
import subprocess
import queue
import copy
import os
import traceback
import hashlib
import time
import logging
from pathlib import Path
from modules.vm.dosvm import DosVM
from modules.vm.vmconfig import VMConfig

logger = logging.getLogger(__name__)

# на данный момент цель - следующее разделение обязанностей:
# вся имплементация, т.е. работа с qemu (именно с командой запуска), в классе ВМ
# VMManager - набор скриптов для подготовки файлов и упрощения запуска

def format_exception(e: Exception):
    """adds traceback to error message"""

    tb = traceback.extract_tb(e.__traceback__)[-1]
    return "error message: " + str(e) + " file " + tb.filename + " line " + str(tb.lineno)

class VMManager():
    """VMManager - класс для управления общими ресурсами виртуальных машин."""

    SOURCES_PATH = Path("/drives")
    VMS_PATH = Path('/vms')
    DEFAULT_BOOT_IMAGE = SOURCES_PATH / "msdos_clean.qcow2"
    # TMP_PATH = DRIVES_PATH + Path("/tmp")

    def __init__(self):
        self.default_img_conf: VMConfig
        # init folders
        self.VMS_PATH.mkdir(parents=True, exist_ok=True)

        # набор портов 5900-6000
        self._ports = queue.LifoQueue()
        for p in range(6000, 5899, -1):
            # TEMP
            # p = p - 100
            self._ports.put(p)

        # лок на файлы дисков
        self._sources_lock = threading.Lock()

        self._prepare_templates()
        logger.info("Configured default vm")

    def default_config(self) -> VMConfig:
        """defines and returns a default config"""

        return copy.deepcopy(self.default_img_conf)

    def _prepare_templates(self):
        # define empty vm
        conf = VMConfig(str(self.DEFAULT_BOOT_IMAGE))
        conf.enable_vnc()

        # init vm
        vm = self.get_vm(conf)

        # let it init
        time.sleep(0.5)
        vm.send_key(["kp_enter"])

        # time.sleep(25)
        time.sleep(15) #longer in prod

        # save dump
        default_img_dump = self.SOURCES_PATH / "default.dump"
        default_img_dump.parent.mkdir(exist_ok=True)

        logger.debug("Saving default vm state")
        vm.save_to_file(str(default_img_dump))

        vm.stop()
        # implement cleaning afterwards

        conf.set_vmstate(str(default_img_dump))
        self.default_img_conf = conf

    def request_port(self) -> int:
        """get a free port from a pool"""
        try:
            port = self._ports.get()
            return port
        except queue.Empty:
            return None 

    def return_port(self, port:int) -> None:
        """return a port to the pool"""
        self._ports.put(port)

    def copy_drive(self, source:str, dest:str) -> str:
        """создает оверлей - копию исходного диска для использования в ВМ,
        source и dest - пути до файлов"""

        with self._sources_lock:
            subprocess.run([
                    "qemu-img", "create", "-f", "qcow2",
                    "-b", source,
                    "-F", "qcow2", dest
                ], check=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        return dest

    def copy_file(self, source:str, dest:str) -> str:
        """plain file copy"""
        with self._sources_lock:
            subprocess.run([
                    "cp",  source, dest
                ], check=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        return dest

    def create_iso(self, sources:list[str]|str, dest:str) -> str:
        """sources - folders or files, dest - file"""
        if isinstance(sources, str):
            sources = [sources]

        with self._sources_lock:
            subprocess.run(["mkisofs", "-o", dest, "-iso-level", "1"] + sources, check=True, 
                           stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)

    def clear_resources(self, vm:DosVM):
        """clears resources referenced in a VM. net yet implemented"""
        # TODO.
        # function to clean up after vm work
        return vm

    def copy_resources(self, config:VMConfig, folder:str) -> VMConfig:
        """подготавливает файлы, нужные для запуска ВМ:
        для каждой виртуалки создается папка, туда копируются исходники, 
        туда же сохраняются медиа, возвращает новый конфиг.
        folder - путь к папке, где будут файлы ВМ"""

        # dirs creation
        vm_folder = Path(folder)
        vm_folder.mkdir(parents=True, exist_ok=True)

        drives_folder = vm_folder / 'drives'
        drives_folder.mkdir(True, exist_ok=True)

        scr_folder = vm_folder / 'screendumps'
        scr_folder.mkdir(True, exist_ok=True)

        # updating the config
        new_conf = copy.deepcopy(config)

        # copy disks
        new_conf.disks = []
        for disk in config.disks:
            local_name =  "disk_" + hashlib.md5(disk.encode()).hexdigest()[:4]
            local_path = str(drives_folder / local_name)

            new_conf.add_disk(self.copy_drive(disk, local_path))

        # copy cds
        new_conf.cds = []
        for cd in config.cds:
            local_name = "cd_" + hashlib.md5(cd.encode()).hexdigest()[:4]
            local_path = str(drives_folder / local_name)

            new_conf.add_cd(self.copy_file(cd, local_path))

        return new_conf

    def get_vm(self, config:VMConfig=None, vm_id:str=None) -> DosVM:
        """starts a VM for a config, configs instance parameters from pool"""
        vm_id = vm_id if vm_id else os.urandom(2).hex()
        vm_folder = self.VMS_PATH / vm_id

        if config is None:
            config = self.default_config()

        adapted_config = self.copy_resources(config, vm_folder)

        try:
            vm = DosVM(adapted_config, vm_id)
        except OSError as e:
            logger.error("Error creating a VM %s", str(e), exc_info=True)
            return None

        # instance parameters
        if config.vnc:
            # get port
            port = self.request_port()

            # return on stop
            def return_port(vm:DosVM):
                self.return_port(vm.vnc_port)

            # vm.set_stop_callback(cb)
            cb = return_port
        else:
            port = None
            cb = None

        return vm.boot(vnc_port=port, on_stop=cb)

# test run:
# from modules.vm.dosvm import DosVM
# from modules.vm.vmconfig import VMConfig
# from modules.vm.vm_manager import VMManager

# mng = VMManager()
# mng.copy_file("/drives/tyag.IMA", "/drives/test" )

# conf = VMConfig("/drives/msdos_clean.qcow2")
# conf.enable_vnc()

# mng.create_iso("/tyagunov_sources/tl", "/tyag.iso")
# conf.add_cd("/tyag.iso")

# vm = mng.get_vm(conf)
