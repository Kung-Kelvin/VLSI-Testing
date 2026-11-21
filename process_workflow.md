```mermaid
flowchart TB
	A[Circuit structural information and application]
	B[Fault list generation]
	C[Set weights to POs based on application]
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
