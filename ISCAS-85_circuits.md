# ISCAS-85 circuits
|Circuit|Benchfile|Description|I/O bus|Information Link|
|---|---|---|---|---|
|C432|[benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c432.bench)|27-channel interrupt controller|[bus](./ISCAS-85_circuits.md#c432)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c432.html)|
|c499/c1355|[c499 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c499.bench)<br>[c1355 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c1355.bench)|32-Bit Single-Error-Correcting Circuit|[bus](./ISCAS-85_circuits.md#c499)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c499.html)|
|c880|[c880 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c880.bench)|8-bit ALU|[bus](./ISCAS-85_circuits.md#c880)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c880.html)|
|c1908|[c1908 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c1908.bench)|16-bit single-error-correcting and double-error-detecting (SEC/DED) circuit|[bus](./ISCAS-85_circuits.md#c1908)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c1908/c1908.html)|
|c2670|[c2670 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c2670.bench)|12-bit ALU and controller|[bus](./ISCAS-85_circuits.md#c2670)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c2670/c2670.html)|
|c3540|[c3540 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c3540.bench)|8-bit ALU|[bus](./ISCAS-85_circuits.md#c3540)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c3540/c3540.html)
|c5315|[c5315 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c5315.bench)|9-bit ALU|[bus](./ISCAS-85_circuits.md#c5315)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c5315/c5315.html)
|c6288|[c6288 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c6288.bench)|16x16 multiplier|[bus](./ISCAS-85_circuits.md#c6288)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c6288.html)
|c7552|[c7552 benchfile](./fsim-contest.github/fsim-contest.github/data.nogit/c7552.bench)|32-bit adder/comparator|[bus](./ISCAS-85_circuits.md#c6288)|[information](https://tumbleweed.nu/r/iscas.restore/doc/trunk/c7552/c7552.html)

## Funcional metrics 
|Circuit type|Intended functionality|Functional metric(s)|value|
|---|---|---|---|
|Arithmetic-Logic Unit (ALU)|Perform arithmetic and logical operations correctly|<ul><li>operation coverage</li><li>operand coverage</li><li>output correctness</li><li>flag correctness</li></ul>|
|Single error correcting and double error detection (SEC/DED)|the ability to detect and correct errors unders specific fault conditions|<ul><li>Single-error correction rate</li><li>double-error detection rate</li><li>miscorrection rate</li></ul>|
|multiplier|by arithmetic correctness|<ul><li>Arithmetic mismatch rate</li><li>operand-space coverage</li><li>error magnitude</li></ul>|
|memory|by the ability to store, retrieve and preserve data correctly|<ul><li>Read/write correctness</li><li>Retention</li><li>address coverage</li><li>data-pattern coverage</li></ul>|
|AI accelerators|Effect on the inference output|<ul><li>Accuracy drop</li><li>top-1 flip rate</li><li>output deviation</li></ul>|
## Bus translations
### C432
|I/O Bus|Function|ISCAS-85 Netlist numbers|
|---|---|---|
|A[8:0]|Highest priority input bus|1, 11, 24, 37, 50, 63, 76, 89, 102|
|B[8:0]|Middle priority input bus|8, 21, 34, 47, 60, 73, 86, 99, 112|
|C[8:0]|Lowest priority input bus|14, 27, 40, 53, 66, 79, 92, 105, 115|
|E[8:0]|Channel enable input bus|4, 17, 30, 43, 56, 69, 82, 95, 108|
|PA,PB,PC|Requesting bus output|223, 329, 370|
|Chan[3:0]|Requesting channel output|421, 430,  431, 432|

### C499
|I/O buses|Function|ISCAS-85 Netlist numbers|
|---|---|---|
ID[0:31]|Input data|1, 5, 9, 13, 17, 21, 25, 29, 33, 37, 41, 45, 49, 53, 57, 61, 65, 69,73, 77, 81, 85, 89, 93, 97, 101, 105, 109, 113, 117, 121, 125|
IC[0:8]|Input code|129, 130, 131, 132, 133, 134, 135, 136|
R|Read line|137|
OD[0:31]|Corrected output data|724-755|

### C1355
The c1355 circuit has the same overall function as c499; it differs in that all XOR primitives of c499 are expanded to their four-NAND-gate equivalents.

### C880
I/O buses|Function|ISCAS-85 Netlist numbers|
|---|---|---|
A[8:0]|Main A bus|268,91, 96, 101, 106, 111, 116, 121, 126|
B[7:0]|Main B bus|159, 165, 171, 177, 183, 189, 195, 201|
C[25:0]|Control bus|207, 135, 156, 90, 89, 88, 87, 86, 85, 80, 75, 74, 73,|72, 68, 59, 55, 51, 42, 36, 29, 26, 17, 13, 8, 1|
D[3:0]|4-bit bus|143, 146, 149, 153|
F[7:0]|Output function|878,879,880,874,863,864,865,850|
G[3:0]|4-bit bus|8, 51, 17, 152|
C in|Carry in|261|C8|Carry out|866

### C1908
I/O|Netlist number|
|---|---|
InDataBus[15:0] (IN)|146, 143, 140, 137, 134, 131, 128, 125, 122, 119, 116, 113, 110, 107, 104, 101|
InCheckBits[5:0]|224, 221, 227, 210, 214, 217|InExtSynBits[3:0]|469, 472, 475, 478|
E,B,F (control inputs)|902, 953, 952|
G,H,K,L (control inputs)|234, 237, 898, 900|
OutDataBus[15:0] (OUT)|48, 45, 42, 39, 36, 33, 30, 27, 24, 21, 18, 15, 12, 9, 6, 3|
OutSynCheckBits[5:0] (SC)|51, 66, 54, 57, 60, 63|
ByteParHi (BPH)|72|
ByteParLo (BPL)|69|
UncorrError (UE)|75

### C2670

Inputs|Netlist numbers|
|---|---|
ContA0, ContA1|651, 543|
ContB0, ContB1|2105, 2104|
ContZ0. ContZ1|16, 29|
ContEq|11|
ContMask0,1,2|8, 1384, 40|
ContAlpha|!B[5]. ContMask2. B[4]. !ContMask1|
ContBeta|!B[5]. ContMask2. (!B[4] + ContMask1)|
ContPar0,1,2,3|14, 37, 2106, 567|
ParTreeIns[11:0]|(fanin of Q,R,S)|2096, 2100, 2678, 2454, 2451, 2446, 2443, 2438, 2435, 2430, 2427, 2474|
InTbus[7:0]|108, 57, 120, 69, 96, 82, 132, 44|
MiscRandomIns[11:0]|3, 1, 483, 36, 15, 2, 661, 7, 94, 1083, 2066, 452|
MiscMuxIn|559|
MiscMuxCont0,1|868, 860|
OutYgreaterX (Y>X)|329|
OutYgreaterX_Equal<br>(Y>X)#1 == (Y>X)#2|231|
OutZequalW (Z==W)|150|
OutNot_ZequalW (Z != W)|311|
OutParCheck|308|
OutNot_ParCheck|225|
ParChkOuts[7:0]|261, 325, 319, 401, 229, 227, 397, 395|
OutTbus[7:0]|238, 237, 236, 235, 221, 220, 219, 218|
MiscMuxOuts[10:0]|280, 321, 323, 331, 153, 148, 145, 297, 284, 282, 295|
MiscBusOuts[12:0]|164, 160, 162, 171, 168, 166, 299, 301, 286, 303, 288, 305, 290|
MiscRandomOuts[17:0]|158, 188, 176, 259, 234, 217, 223, 156, 173, 369, 367, 411, 384, 337, 409, 391, 350, 335

### C3540
Input|Netlist numbers|
|---|---|
A[7:0]|50, 58, 68, 77, 87, 97, 107, 116|
B[7:0]|226, 232, 238, 244, 250, 257, 264, 270|
Q[7:0]|124, 125, 128, 132, 137, 143, 150, 159|
R[7:0]|283, 294, 303, 311, 317, 322, 326, 329|
T[1:0]|222, 223|Cin|330|K|274|
Cont[13:0]|2897, 200, 190, 179, 343, 213, 169, 45, 41, 1698, 33, 20, 13, 1|
Z[7:0]|375, 378, 381, 384, 387, 390, 393, 396|
OddParZ, OddParZ_Cont|402, 405|
OddParA|351|
OddParB|358|
NotZeroZ, ZeroZ_Cont|407, 409|
XCarry2, Cout_in0|399, 369|
PropThru|372|
MiscOuts[4:0]|353, 355, 361, 364, 367

### C5315
Input|Line number|
|---|---|
X0[8:0]|293, 302, 308, 316, 324, logic 1, 341, 351, 361|
X1[8:0]|299, 307, 315, 323, 331, 338, 348, 358, 366|
MuxSelX|332|
A[8:0]|logic 1, logic 1, 479, 490, 503, 514, 523, 534, logic 1|
Y0[8:0]|206, 210, 218, 226, 234, 257, 265, 273, 281|
Y1[8:0]|209, 217, 225, 233, 241, 264, 272, 280, 288|
MuxSelY|335|
B[8:0]|446, 457, 468, 422, 435, 389, 400, 411, 374|
CinFX, CinFY|54, 4|
CinPX,CinPY|2174, 1497|
WpX[1:0]|120, 94|
WpY[1:0]|118, 97|
QP1,QP2,QP3,QP4|176, 179, 14, 64|
Q1[8:0]|191, 194, 197, 203, 200, 149, 155, 188, 182|
Q2[8:0]|161, 164, 167, 173, 170, 146, 152, 158, 185|
Q3[8:0]|109, 46, 100, 91, 43, 76, 73, 67, 11|
Q4[8:0]|106, 49, 103, 40, 37, 20, 17, 70, 61|
WFX[8:0]|123, 121, 116, 112, 52, 130, 119, 129, 131|
WFY[8:0]|115, 114, 53, 113, 122, 128, 127, 126, 117|
MuxSel[10:0]|4091, 4092, 137, 4090, 4089, 4087, 4088, 1694, 1691, 1690, 1689|
CF[7:0]|248, 251, 242, 254, 3552, 3550, 3546, 3548|
CP[3:0]=CF[7:4]|248, 251, 242, 254|
ParYin= MuxSelY ? ParYin0 : ParYin1<br>(ParYin0, ParYin1)|289, 292|
ParXin= MuxSelX ? ParXin0 : ParXin1<br>(ParXin0, ParXin1)|369, 372|
ContParChk[5:0]|562, 245, 552, 556, 559, 386|
MiscMuxIn[17:0]|123 (=WFX[8]), 132, 23, 80, 25, 81, 79, 82, 24, 26, 86, 83, 88, 88, 87, 83, 34, 34|
MiscContIn[7:0]|4115, 135, 3717, 3724, 141, 2358, 31, 27|
MiscIn[8:0]|545, 549, 3173, 136, 1, 373, 145, 2824, 140|
OP1,OP2,OP3,OP4|658, 690, 767, 807|
OF1[8:0]|654, 642, 651, 648, 645, 670, 667, 664, 661|
OF2[8:0]|688, 676, 685, 682, 679, 702, 699, 696, 693|
OF3[8:0]|727, 747, 732, 737, 742, 752, 757, 762, 722|
OF4[8:0]|712, 787, 772, 777, 782, 792, 797, 802, 859|
NXF[8:0]|824, 826, 828, 830, 832, 834, 836, 838, 822|
NYF[8:0]|863, 865, 867, 869, 871, 873, 875, 877, 861|
CoX,CoY|(629, 618) * , (591, 621) *|PoX,PoY|843, 882|
ParityChk[4:0]|998, 1002, 1000, 1004, 854|
ZeroFlagOut[3:0]|585, 575, 598, 610|
MiscMuxOut[10:0]|623, 813, 818, 707, 715, 639, 673, 636, 820, 717, 704|
MiscOut[25:0]|593, 594, 602, 809, 611, 599, 612, 600, 850, 848, 849, 851, 887, 298, 926, 892, 973, 993, 144, 601, 847, 815, 634, 810, 845, 656

### C6288
I/O Busses|Function|ISCAS-85 Netlist Numbers
|---|---|---|
A[15:0]|A bus|256, 239, 222, 205, 188, 171, 154, 137, 120, 103, 86, 69, 52, 35, 18, 1|
B[15:0]|B bus|528, 511, 494, 477, 460, 443, 426, 409, 392, 375, 358, 341, 324, 307, 290, 273|
P[31:0]|Product bus|6287, 6288, 6280, 6270,6260, 6250, 6240, 6230, 6220, 6210, 6200, 6190,6180, 6170, 6160, 6150, 6123, 5971, 5672, 5308, 4946, 4591, 4241, 3895, 3552, 3211, 2877, 2548, 2223, 1901, 1581, 545

### c7552
Input|Netlist numbers|
|---|---|
XA0[31:0]|213, 214, 215, 216, 209, 153, 154, 155, 156, 157, 158, 159, 160, 151, 219, 220, 221, 222, 223, 224, 225, 226, 217, 231, 232, 233, 234, 235, 236, 237, 238, logic 0|
XA1[31:0]|10 *{logic 1}, 135, 144, 138, 147, 66, 50, 32, 35, 47, 121, 94, 97, 118, 100, 124, 127, 130, 103, 23, 26, 29, 41|
XB[33:0]|1496, 1492, 1486, 1480, 106, 1469, 1462, 2256, 2253, 2247, 2239, 2236, 2230, 2224, 2218, 2211, 4437, 4432, 4427, 4420, 4415, 4410, 4405, 4400, 4394, 3749, 3743, 3737, 3729, 3723, 3717, 3711, 3705, 3701|
YA1[31:0]|88, 112, 87, 111, 113, 110, 109, 86, 63, 64, 85, 84, 83, 65, 62, 61, 60, 79, 80, 81, 59, 78, 77, 56, 55, 54, 53, 73, 75, 76, 74, 70|
YB0[33:0]|2204, 1455, 166, 167, 168, 169, logic 1, 173, 174, 175, 176, 177, 178, 179, 180, 171, 189, 190, 191, 192, 193, 194, 195, 196, 187, 200, 201, 202, 203, 204, 205, 206, 207, logic 0|
!Sel|18|
CinX, CinY|4526, 89|
Mask=!Mask1+!Mask2<Br>Mask1, Mask2|112, 9|
XYAext, XYBext|38, 4528|
PCXA0[6:0]|logic 1, 211, 212, 161, 227, 239, 229|
PCXA1[6:0]|3*{logic 1}, 141, 115, 44, 41|
PCYA0[6:0]|1459, 1496, 1492, 2208, 4398, 3701, 3698|
PCYA1[6:0]|114, 2204, 1455, 82, 58, 70, 69|
PCYB0[6:0]|170, 164, 165, 181, 197, 208, 198|
StrbIn[15:0]|199, 188, 172, 162, 186, 185, 182, 183, 230, 218, 152, 210, 240, 228, 184, 150|
MiscIn[7:0]|57, 5, 133, 134, 1197, 15, 163, 1|
SumX[33:0]|469, 471, 327, 330, 333, 336, 324, 298, 301, 304, 307, 310, 313, 316, 319, 295, 347, 350, 353, 356, 359, 362, 365, 368, 344, 376, 379, 382, 385, 388, 391, 394, 397, 373|
!SumPar[3:0]|338, 321, 370, 399|
CoutX1, CoutX2|(270, 246) * , (273, 276) *|
CoutY1, CoutY2|(258, 264) * , 249|
CoutY_17|252|
ParCheck[3:0]|416, 414, 412, 418|
XBbuf[33:0]|440, 438, 442, 444, 446, 448, 436, 480, 482, 484, 486, 488, 490, 492, 494, 478, 524, 526, 528, 530, 532, 534, 536, 538, 522, 544, 546, 548, 550, 552, 554, 556, 558, 542|
StrbOut|410, 408. 406, 404|
PCYA0buf[3:0]|450, 496, 540, 560|
MiscOut[5:0]|402, 289, 292, 279, 278, 2