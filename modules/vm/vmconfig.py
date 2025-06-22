# from pathlib import Path, WindowsPath

drive_letters = [chr(l) for l in range(ord("A"), ord("A") + 26)]

class VMConfig:
    """класс предварительных настроек виртуальной машины.
    включает настройки, не зависящие от конкретной инстанции.
    (то есть такие, чтобы ВМы с одинаковым конфигом
    можно было запустить параллельно, не включает айди, внс порт и сокет файл)"""

    def __init__(self, boot_disk:str):
        # drives - virtual
        # disks - (hard) disks
        # prly should unhardcode hard disk as boot
        self.disks:list[str] = []
        self.cds:list[str] = []
        self.disks.append(boot_disk)

        self.floppy_a:str = None
        self.floppy_b:str = None
        self.vnc: int = False
        self.vmstate:str = None

    def enable_vnc(self, value=True):
        """enables vnc server"""

        self.vnc = value

    def set_vmstate(self, path:str):
        """defines a state dump to be loaded on boot"""

        self.vmstate = path

    def add_disk(self, image_path:str) -> str:
        """adds the drive image to be mounted, returns the drive letter"""
        self.disks.append(image_path)

        # make it return the drive letter

    def add_cd(self, image_path:str) -> str:
        """adds the cd_rom image to be mounted (readonly), returns the drive letter"""
        self.cds.append(image_path)

        # make it return the drive letter

    def get_drives(self) -> list:
        """returns list of [letter, path] pairs"""
        all_drives = [self.floppy_a, self.floppy_b]
        all_drives += self.disks
        all_drives += self.cds

        return zip(drive_letters, all_drives)

    # def map_file(self, source, dest):
    #     """copies a file from host on path source
    #     to vm path dest. drive with specified letter must exist in config beforehand.
    #     folder copy support planned in future"""

    #     source = Path(source)
    #     dest = WindowsPath(dest)

    #     dest_drive_letter = dest.drive[0].upper()
    #     if dest_drive_letter not in self.drives.keys() \
    #         and dest_drive_letter != "C":

    #         raise Exception(f"{dest_drive_letter} drive is not mounted") # pylint: disable=broad-exception-raised

    #     self.file_map[str(source)] = str(dest)
