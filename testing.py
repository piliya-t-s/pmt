from modules.simulation.session import ProgramSession
from modules.simulation.semestr2_input import Semestr2Input
from modules.simulation.simulator import Simulator
from modules.vm.vm_manager import VMManager
from modules.simulation.semestr2_input import Semestr2Input
from modules.simulation.iteration import Iteration
from modules.vm.dosvm import ConsoleDevice

mng = VMManager()
s = ProgramSession(mng)

inp = Semestr2Input({		"m1": "333",		"Jnz": "200",		"x1": "0.120",		"y1": "0.006",		"m2": "14.000",		"Jby": "0.100",		"Jbz": "0.050",		"h": "0.290",		"r": "0.400",		"m3(1)": "0.5",		"m3(2)": "0.5",		"m3(3)": "0.5",		"m3(4)": "0.5",		"m4(1)": "5",		"m4(2)": "5",		"m4(3)": "5",		"m4(4)": "5",		"Jmz1": "0.010",		"Jmz2": "0.010",		"Jmz3": "0.010",		"Jmz4": "0.010",		"Jon1": "0.007",		"Jon2": "0.007",		"Jon3": "0.007",		"Jon4": "0.007",		"Joz1": "0.003",		"Joz2": "0.003",		"Joz3": "0.003",		"Joz4": "0.003",		"a1": "0.540",		"a2": "0.540",		"a3": "-0.540",		"a4": "-0.540",		"b1": "0.290",		"b2": "-0.290",		"b3": "0.290",		"b4": "-0.290",		"p1": "0.050",		"p2": "0.050",		"p3": "0.050",		"p4": "0.050",		"c1": "0.040",		"c2": "0.040",		"c3": "0.040",		"c4": "0.040",		"d1": "0.038",		"d2": "0.038",		"d3": "0.038",		"d4": "0.038",		"x3(1)": "0",		"x3(2)": "0",		"x3(3)": "0",		"x3(4)": "0",		"z3(1)": "0",		"z3(2)": "0",		"z3(3)": "0",		"z3(4)": "0",		"z4(1)": "0",		"z4(2)": "0",		"z4(3)": "0",		"z4(4)": "0",		"Gв": "0.9",		"Gм": "0.1",		"Gо": "0.1",		"Gд": "0.1",		"Umax": "36",		"Tg": "0.015",		"n0": "30",		"Кп": "30",		"Кпс": "50",		"Cm": "0.080",		"Cl": "0.080",		"Ки": "0",		"Кис": "5",		"Ry": "1.1",		"Tf": "0.100",		"Кд": "100",		"Радиус": "9",		"Скорость": "0.75",		"Отклонение": "0.1",		"Время": "150", "Тип траектории": "1"})

s._boot(inp)
print(s.vm._com_socket_path)
s.vm.terminal_command("DIR")
# s.vm.boot()

# s.vm._set_con_dev(ConsoleDevice.COM1)
# s.vm._qmp_send("a")
# s.vm._read_com_socket()