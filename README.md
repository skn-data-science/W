# Maszyna W (The W Machine)

The W Machine is a browser-based simulator for learning how a processor executes a program. Write a few lines of W Machine assembly (ASMW), then watch the control signals light up as the processor moves values between registers, reads memory, and performs arithmetic.

**[Open the simulator](https://wmaszyna.netlify.app/)** · [Run locally](#run-locally) · [Mobile application](#mobile-application)

## Mobile application

The mobile version of the W Machine simulator is being developed
as part of the Excellence Initiative – Research University (IDUB)
programme at the Silesian University of Technology by members
of the Data Science Student Research Group.

The mobile application's source code and build instructions
are available on the dedicated [mobile branch](https://github.com/skn-data-science/W/tree/mobile).

## What happens inside the machine?

Instructions and data share the same memory. The program counter (`L`) points to the next instruction, and the instruction register (`I`) holds the word fetched from memory. The address register (`A`) selects a memory cell, and the word register (`S`) holds the word being read or written. The arithmetic logic unit (ALU) updates the accumulator (`Ak`).

```mermaid
flowchart LR
    accTitle: How instructions and data move through the W Machine
    accDescr: The program counter and instruction register supply addresses. The memory interface exchanges words with main memory, the instruction register, and the arithmetic logic unit.
    L["L · Program counter"] -->|Next instruction address| MEMIF["A · Memory address<br/>S · Memory word"]
    I["I · Instruction register"] -->|Operand address| MEMIF
    MEMIF -->|Fetched instruction| I
    MEMIF <-->|Reads and writes| MEMORY["Main memory<br/>Instructions and data"]
    MEMIF <-->|Data words| ALU["ALU and Ak · Accumulator"]
```

An instruction such as `ADD` takes several **micro-steps**. Each micro-step activates a group of control signals to move a word over a bus, load a register, or perform an operation. In **Manual mode**, you can select the signal arrows yourself and click **Execute step** to see what they do.

## Run your first program

1. If the interface is in Polish, open Settings and select **Angielski** (English).
2. Select **Program** → **ASM source** and replace the sample with the code below.
3. Click **Compile**, open **Microcode**, and click **Run**. Use **Next step** to follow one micro-step at a time.

```text
LOAD STARTVAL
ADD INCREMENT
STORE RESULT
STOP

STARTVAL:  DATA 7
INCREMENT: DATA 5
RESULT:    DATA 0
```

`DATA` initializes a memory cell. A label such as `STARTVAL` names its address, so `LOAD STARTVAL` reads the value `7` from that address.

| Instruction     | What you should see                      |
| --------------- | ---------------------------------------- |
| `LOAD STARTVAL` | The accumulator (`Ak`) becomes `7`.      |
| `ADD INCREMENT` | The accumulator becomes `12`.            |
| `STORE RESULT`  | Memory cell `6` now holds `12`.          |
| `STOP`          | Execution halts with `12` still in `Ak`. |

## Pause and inspect

With **Reset registers on compile** enabled in Settings, return to **ASM source** and click **Edit**, then **Compile** to restore the initial values. In **Microcode**, click the dot beside row `3`, the first micro-step of `ADD`. **Run** pauses before that row. At this point `Ak` is `7` and memory cell `6` still holds `0`. Advance with **Next step** and watch the highlighted signals. The **Console** shows compilation and runtime messages.

For a longer exercise, open **Settings** → **Choose lab**. The built-in labs cover loops, subroutines, character I/O, and interrupts. Settings also lets you change the memory size and enable features such as the stack and external devices.

## Run locally

Use Node.js 24+ and npm. From the repository root, run the following commands and open [localhost:3000](http://localhost:3000).

```sh
cd w-main
npm ci
npm run dev
```

Use `npm run build` and `npm start` for a production server, or `npm run build:static` for a static export in `out/`. See [`.env.example`](w-main/.env.example) for optional configuration.

## Repository map

- [`w-main/src/Machine/`](w-main/src/Machine/) — simulator state, micro-operations, and [built-in labs](w-main/src/Machine/Data/Labs.js).
- [`w-main/src/Assembler/`](w-main/src/Assembler/) — ASMW compiler and [instruction reference](w-main/src/Assembler/Docs/Commands.md).
- [`w-main/src/app/`](w-main/src/app/), [`w-main/src/Components/`](w-main/src/Components/), and [`w-main/src/Editor/`](w-main/src/Editor/) — web app, machine diagram, and code editors.
- [`w-main/Tests/`](w-main/Tests/) — unit and browser tests.
- [`w-main/HfProxy/`](w-main/HfProxy/) and [`w-main/WebSocketProtocol.md`](w-main/WebSocketProtocol.md) — optional chat proxy and ESP32 connection guide.

## License

This project is licensed under the [Apache License 2.0](License).
