```mermaid
flowchart TB
	A[Circuit structural information and functionality]
	B[Fault list generation]
	C[Set weights to POs based on functionality]
	D[Calculate fault impact Score-s]
	E[Remove all faults with impact Score-s less than desired impact]
	F[Remaining faults]
	G[Test Generation
ATPG]
	A-->B & C-->D-->E-->F -->G
```
## Setting weights to POs based on applications
Initially manually

## Fault impact calculation
Initial scoring formula
$$Score(s)=\frac{\sum_i{A_{s,i}W_i}}{\sum_i{W_i}}*100\%$$
>[!warning]
>This formula assigns the same impact score for ALL faults under the same signal impact for SAF0 = impact for SAF1

## ATPG
Initially SAT-based
Recommended by prof. Wen to consider
- PODEM
- FAN
- SAT-based

# Definitions
## Functionality 
In VLSI testing, **functionality** is defined 
- as the chip's ability to perform the exact logical operations, computations, and behaviors specified in its original design blueprint (its architectural specification or HDL code like Verilog/VHDL). 
- is the **intended logical behavior** of the chip, and functional testing ensures the physical hardware faithfully reproduces that behavior.
the quality of being useful and suited for a purpose, or the specific tasks and capabilities a system, tool or object can perform.
- Exact logical, electrical and architectural behavior deined in the chip's specification
	- does the circuit produce the right outputs for given inputs? 
	- runs actual operational patterns at speed to verify the chip executes real instructions properly 
- <span style='color:yellow'>Functional description/block diagram: Explains the internal registers, state machines, timing diagrams and pin behaviours </span>
### Types-relationship:
- ASIC: functionality is hardcoded and stripped down to serve a single applications
- FPAG/General-purpose CPU: functionality is programmable or broad enough to support may different applications 
