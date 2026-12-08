```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {'fontSize': '28px', 'fontFamily': 'Arial'}}}%%
flowchart TB
	subgraph User_provided
		A-->B & C & D
	end
	subgraph Algorithm_calculated
		B --> E
		C --> F
		D --> G
		E & F --> H
		G & H --> I
		I --> J --> K["End"]
	end
	A["Start"]
	B["Strutural information"]
	C["Functionality information"]
	D["Test budget"]
	E["Testability Analysis"]
	F["Weight assignation and
Metrics for error measurement"]
	G["Impact threshold"]
	H["Fault ranking"]
	I["Remove fault whose ranking is below desired threshold"]
	J["ATPG"]
	
	classDef oldMethod fill:#3b2f1b,stroke:#d97706,stroke-width:2px,color:#fef3c7
	classDef newMethod fill:#0f343d,stroke:#22d3ee,stroke-width:2px,color:#ecfeff
	classDef researchFocus fill:#2e1845,stroke:#e879f9,stroke-width:2.5px,stroke-dasharray:6 3,color:#fae8ff
	classDef neutral fill:#1f2937,stroke:#6b7280,stroke-width:1.5px,color:#f9fafb

	class A,K neutral
	class B,E oldMethod
	class C,D,H,I newMethod
	class F,G,J researchFocus
```
## Expectations
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {'fontSize': '22px', 'fontFamily': 'Arial'}}}%%
flowchart TB
    subgraph conventional["Conventional Approach"]
        B
    end

    subgraph proposed["Proposed Approach"]
        D --> E
    end

    A --> B & D
    B & E --> C
    C -->|Ignoring fault impact| F["Test vector set 1"]
    C -->|Considering fault impact| G["Test vector set 2"]

    A["Start"]
    B["LSI structural info"]
    C["Test generation"]
    D["Structural info + Functional info + 
Test budget limit"]
    E["Fault ranking and selection"]

    classDef oldMethod fill:#3b2f1b,stroke:#d97706,stroke-width:2px,color:#fef3c7,font-size:20px
    classDef newMethod fill:#0f343d,stroke:#22d3ee,stroke-width:2px,color:#ecfeff,font-size:20px
    classDef neutral fill:#1f2937,stroke:#6b7280,stroke-width:1.5px,color:#f9fafb,font-size:20px

    class A,F,G neutral
    class B oldMethod
    class D,E newMethod
    class C neutral

    style conventional fill:#292015,stroke:#d97706,stroke-width:2px,color:#fef3c7
    style proposed fill:#102b32,stroke:#22d3ee,stroke-width:2px,color:#ecfeff

    linkStyle default stroke:#9ca3af,stroke-width:2px
```
## Problems with Conventional testing
```mermaid
flowchart TB
    A --> B & C
    C --> D
    B --> E
    E --> F & G
    F & G --> H

    A["Conventional Structural Fault Evaluation"]
    B["Low-impact Faults remain in evaluation"]
    C["Limited alignment with Application-level requirements"]
    D["Potential drop in Test quality"]
    E["Potentially Unnecessary Test Generation Effort"]
    F["Larger test Data Volume"]
    G["Longer Test Application Time"]
    H["Higher Tester Resource Usage"]

    classDef neutral fill:#1f2937,stroke:#6b7280,stroke-width:1.5px,color:#f9fafb,font-size:20px
    classDef oldMethod fill:#3b2f1b,stroke:#d97706,stroke-width:2px,color:#fef3c7,font-size:20px
    classDef newMethod fill:#0f343d,stroke:#22d3ee,stroke-width:2px,color:#ecfeff,font-size:20px
    classDef danger fill:#450f16,stroke:#ef4444,stroke-width:2.5px,color:#fee2e2,font-size:20px

    class A neutral
    class B,E oldMethod
    class C newMethod
    class D,F,G,H danger

    linkStyle default stroke:#9ca3af,stroke-width:2px
```
## Timeline 
```mermaid
gantt
title research timeline
dateFormat YYYY-MM-DD
section Year 1
	Literature review :a1, 2026-04-01, 90d
	Fault importance modeling and baseline evaluation :after a1, 90d
	Development of selective ATPG : 90d
	Test compaction techniques: 90d

section Year 2
	Adaptive test flow implementation: 2027-04-01, 90d
	Architecture aware-extensions: 90d
	Comprehensive evaluation and refinement: 90d
	Dissemination of results: 90d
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
