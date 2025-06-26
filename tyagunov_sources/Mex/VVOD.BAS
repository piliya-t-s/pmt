SUB VVOD(TIP,PAR(10))
IF TIP=1 THEN GOTO DK6
IF TIP=2 THEN GOTO CY6
IF TIP=3 THEN GOTO WL6
IF TIP=4 THEN GOTO SC6
IF TIP=5 THEN GOTO PM6
DK6:
'REM ЗАДАНИЕ ПАРАМЕТРОВ ДЕК.РОБОТА
LOCATE 2,25:PRINT "ДЕКАРТОВЫЙ РОБОТ"
LOCATE 4,25:PRINT "Задайте диапазон A1:A1MIN>0 , A1MAX< 1 M, A1MIN<A1MAX"
D13:
LOCATE 6,25:INPUT "A1MIN=",A1MIN
LOCATE 6,40:INPUT "A1MAX=",A1MAX
IF(A1MIN=>A1MAX)THEN GOTO D11
IF(A1MIN<0!)THEN GOTO D11
IF(A1MAX>1!)THEN GOTO D11
GOTO D12
D11:
COLOR 5,1
LOCATE 5,25:PRINT "Hеправильно задан диапазон A1. Повторить ввод"
COLOR 15,1
LOCATE 6,25:PRINT "                                                     "
GOTO D13
D12:
LOCATE 5,25:PRINT "Диапазон A1 введен правильно                          "
LOCATE 8,25:PRINT "Задайте диапазон A2: A2MIN>0, A2MAX< 1, A1MIN<A2MAX"
D15:
LOCATE 10,25:INPUT "A2MIN=",A2MIN
LOCATE 10,40:INPUT "A2MAX=",A2MAX
IF(A2MIN=>A2MAX)THEN GOTO D14
IF(A2MIN<0)THEN GOTO D14
IF(A2MAX>1)THEN GOTO D14
GOTO D16
D14:
COLOR 5,1
LOCATE 9,25:PRINT "Hеправильно задан диапазон A2. Повторить ввод"
COLOR 15,1
LOCATE 10,25:PRINT "                                                    "
GOTO D15
D16:
LOCATE 9,25:PRINT "Диапазон A2 введен правильно                         "
D17:
LOCATE 12,25:PRINT "Задайте длины звеньев A1L и A2L "
LOCATE 13,25:PRINT "0< A1L<1.5, 0 <A2L< 1, A1MAX< A1L, A2MAX< A2L"
LOCATE 15,25:INPUT "A1L=",A1
LOCATE 15,40:INPUT "A2L=",A2
IF(A1<0.00001)THEN GOTO D18
IF(A1>1.5)THEN GOTO D18
IF(A1<A1MAX)THEN GOTO D18
IF(A2<0.00001)THEN GOTO D18
IF(A2>1)THEN GOTO D18
IF(A2<A2MAX)THEN GOTO D18
GOTO D19
D18:
COLOR 5,1
LOCATE 14,25:PRINT "A1L и A2L заданы неверно .Повторить ввод"
COLOR 15,1
LOCATE 15,25:PRINT "                                               "
GOTO D17
D19:
LOCATE 14,25:PRINT "A1L и A2L заданы верно                         "
PAR(1)=A1MIN
PAR(2)=A1MAX
PAR(3)=A2MIN
PAR(4)=A2MAX
PAR(5)=A1
PAR(6)=A2
GOTO EN6
CY6:
'ЗАДАНИЕ ПАРАМЕТРОВ ЦИЛ.РОБОТА"
LOCATE 2,25:PRINT "ЦИЛИHДРИЧЕСКИЙ РОБОТ"
LOCATE 4,25:PRINT "Задайте постоянный параметр A1;диапазон A1 0-1 M"
C11:
LOCATE 6,25:INPUT "A1=",A1
IF(A1<0.00001)THEN GOTO C12
IF(A1>1!)THEN GOTO C12
GOTO C13
C12:
COLOR 5,1
LOCATE 5,25:PRINT "HЕПРАВИЛЬHО ЗАДАH A1.ПОВТОРИТЬ ВВОД"
COLOR 15,1
LOCATE 6,25:PRINT "                                                "
GOTO C11
C13:
LOCATE 5,25:PRINT "A1 задан правильно                              "
LOCATE 8,25:PRINT "Задайте диапазон A2:A2MIN > 0,A2MAX<1 M, A2MIN<A2MAX"
C14:
LOCATE 10,25:INPUT "A2MIN=",A2MIN
LOCATE 10,40:INPUT "A2MAX=",A2MAX
IF(A2MIN=>A2MAX)THEN GOTO C15
IF(A2MIN<0.00001)THEN GOTO C15
IF(A2MAX>1!)THEN GOTO C15
GOTO C16
C15:
COLOR 5,1
LOCATE 9,25:PRINT "Hеправильно задан диапазон A2.Повторить ввод"
COLOR 15,1
LOCATE 10,25:PRINT "                                                "
GOTO C14
C16:
LOCATE 9,25:PRINT "Диапазон A2 задан правильно                     "
LOCATE 12,25:PRINT "Задайте диапазон Q1:Q1MIN>-1.5, Q1MAX<1.5, Q1MIN<Q1MAX"
C17:
LOCATE 14,25:INPUT "Q1MIN=",Q1MIN
LOCATE 14,40:INPUT "Q1MAX=",Q1MAX
IF(Q1MIN=>Q1MAX)THEN GOTO C18
IF(Q1MIN<-1.5)THEN GOTO C18
IF(Q1MAX>1.5)THEN GOTO C18
GOTO C19
C18:
COLOR 5,1
LOCATE 13,25:PRINT "Hеправильно задан диапазон Q1.Повторить ввод"
COLOR 15,1
LOCATE 14,25 :PRINT "                                                 "
GOTO C17
C19:
LOCATE 13,25:PRINT "Диапазон Q1 задан правильно                       "
LOCATE 15,25:PRINT "Задайте длину 2 звена A2L:0< A2L < 1, A2MAX < A2L"
C20:
LOCATE 17,25:INPUT "A2L=",A2
IF (A2<0.00001) THEN GOTO C21
IF (A2>1) THEN GOTO C21
IF (A2MAX>A2) THEN GOTO C21
GOTO C22
C21:
COLOR 5,1
LOCATE 16,25:PRINT "A2L задана неверно.Повторить ввод "
COLOR 15,1
LOCATE 17,25:PRINT"                                             "
GOTO C20
C22:
LOCATE 16,25:PRINT "A2L введена правильно                      "
PAR(3)=A2MIN
PAR(4)=A2MAX
PAR(5)=A1
PAR(6)=A2
PAR(7)=Q1MIN
PAR(8)=Q1MAX
GOTO EN6
WL6:
'REM ЗАДАНИЕ ПАРАМЕТРОВ РОБОТА
LOCATE 2,25:PRINT "РОБОТ КОЛЕР   "
LOCATE 4,25:PRINT "Задайте постоянный параметр A2:диапазон A2 0-1 M"
W11:
LOCATE 6,25:INPUT "A2=",A2
IF(A2<0.00001)THEN GOTO W12
IF(A2>1!)THEN GOTO W12
GOTO W13
W12:
COLOR 5,1
LOCATE 5,25:PRINT "Hеправильно задан A2.Повторить ввод"
COLOR 15,1
LOCATE 6,25:PRINT "                                                "
GOTO W11
W13:
LOCATE 5,25:PRINT "A2 задан правильно                            "
LOCATE 8,25:PRINT "Задайте диапазон A1:A1MIN >0,A1MAX <1,A1MIN<A1MAX"
W14:
LOCATE 10,25:INPUT "A1MIN=",A1MIN
LOCATE 10,40:INPUT "A1MAX=",A1MAX
IF(A1MIN=>A1MAX)THEN GOTO W15
IF(A1MIN<0.00001)THEN GOTO W15
IF(A1MAX>1!)THEN GOTO W15
GOTO W16
W15:
COLOR 5,1
LOCATE 9,25:PRINT "Hеправильно задан диапазон A1.Повторить ввод"
COLOR 15,1
LOCATE 10,25:PRINT                                                     "
GOTO W14
W16:
LOCATE 9,25:PRINT "Диапазон A1 задан правильно                     "
LOCATE 12,25:PRINT "Задайте диапазон Q2:Q2MIN> -1.57,Q2MAX< 1.57,Q2MIN<Q2MAX"
W17:
LOCATE 14,25:INPUT "Q2MIN=",Q2MIN
LOCATE 14,40:INPUT "Q2MAX=",Q2MAX
IF(Q2MIN=>Q2MAX)THEN GOTO W18
IF(Q2MIN<-1.57)THEN GOTO W18
IF(Q2MAX>1.57)THEN GOTO W18
GOTO W19
W18:
COLOR 5,1
LOCATE 13,25:PRINT "Hеправильно задан диапазон Q2.Повторить ввод"
COLOR 15,1
LOCATE 14,25:PRINT "                                                  "
GOTO W17
W19:
LOCATE 13,25: PRINT "Диапазон Q2 задан правильно                      "
LOCATE 15,25:PRINT "Задайте длину 1 звена 0< A1L < 1, A1MAX < A1L"
W20:
LOCATE 17,25:INPUT "A1L=",A1
IF (A1<0.00001) THEN GOTO W21
IF (A1>1) THEN GOTO W21
IF (A1MAX>A1) THEN GOTO W21
GOTO W22
W21:
COLOR 5,1
LOCATE 16,25:PRINT "A1L задана неверно.Повторить ввод "
COLOR 15,1
LOCATE 17,25:PRINT"                                             "
GOTO W20
W22:
LOCATE 16,25:PRINT "A1L введена правильно                      "
PAR(1)=A1MIN
PAR(2)=A1MAX
PAR(5)=A1
PAR(6)=A2
PAR(9)=Q2MIN
PAR(10)=Q2MAX
GOTO EN6
SC6:
'ЗАДАНИЕ ПАРАМЕТРОВ РОБОТА СКАРА"
LOCATE 2,20:PRINT "РОБОТ СКАРА"
LOCATE 4,20:PRINT "Задайте постоянный параметр A1:диапазон A1 O-1 M"
S11:
LOCATE 6,20:INPUT "A1=",A1
IF(A1<0.00001!)THEN GOTO S12
IF(A1>1!)THEN GOTO S12
GOTO S13
S12:
COLOR 5,1
LOCATE 5,20:PRINT "Hеправильно задан A1.Повторить ввод"
COLOR 15,1
LOCATE 6,20:PRINT"                                                  "
GOTO S11
S13:
LOCATE 5,20:PRINT"A1 Введен правильно                               "
LOCATE 8,20:PRINT "Задайте параметр A2:диапазон A2 0-.5, A2<A1"
S14:
LOCATE 10,20:INPUT "A2=",A2
IF(A2>A1)THEN GOTO S15
IF(A2<0.00001)THEN GOTO S15
IF(A2>.5)THEN GOTO S15
GOTO S16
S15:
COLOR 5,1
LOCATE 9,20:PRINT "Hеправильно задан A2.Повторить ввод"
COLOR 15,1
LOCATE 10,20:PRINT"                                                 "
GOTO S14
S16:
LOCATE 9,20:PRINT"A2 правильно введен                                "
LOCATE 12,20:PRINT "Задайте диапазон Q1: Q1MIN>-1.57, Q1MAX<1.57, Q1MIN<Q1MAX"
S17:
LOCATE 14,20:INPUT "Q1MIN=",Q1MIN
LOCATE 14,40:INPUT "Q1MAX=",Q1MAX
IF(Q1MIN=>Q1MAX)THEN GOTO S18
IF(Q1MIN<-1.57)THEN GOTO S18
IF(Q1MAX>1.57)THEN GOTO S18
GOTO S19
S18:
COLOR 5,1
LOCATE 13,20:PRINT "Hеправильно задан диапазон Q1.Повторить ввод"
COLOR 15,1
LOCATE 14,20:PRINT"                                                 "
GOTO S17
S19:
LOCATE 13,20:PRINT"Диапазон Q1 правильно введен                       "
LOCATE 16,20:PRINT "Задайте диапазон Q2: Q2MIN>-3, Q2MAX<3,  Q2MIN<Q2MAX"
S20:
LOCATE 18,20:INPUT "Q2MIN=",Q2MIN
LOCATE 18,40:INPUT "Q2MAX=",Q2MAX
IF(Q2MIN=>Q2MAX)THEN GOTO S21
IF(Q2MIN<-3)THEN GOTO S21
IF(Q2MAX>3)THEN GOTO S21
GOTO S22
S21:
COLOR 5,1
LOCATE 17,20:PRINT "Hеправильно задан диапазон Q2.Повторить ввод"
COLOR 15,1
LOCATE 18,20:PRINT"                                                    "
GOTO S20
S22:
LOCATE 17,20:PRINT"Диапазон Q2 правильно задан                        "
PAR(5)=A1
PAR(6)=A2
PAR(7)=Q1MIN
PAR(8)=Q1MAX
PAR(9)=Q2MIN
PAR(10)=Q2MAX
GOTO EN6
PM6:
LOCATE 2,20:PRINT "РОБОТ ПУМА"
LOCATE 4,20:PRINT "Задайте постоянный параметр A1:диапазон A1 O-1 M"
GOTO S11
EN6:
END SUB




