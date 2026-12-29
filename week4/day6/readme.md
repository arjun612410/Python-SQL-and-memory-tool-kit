# Week 4 - Day 6: Linux Text Processing and Operating System Basics

This guide explains the Linux text-processing, shell scripting, CPU and operating-system concepts covered in this lesson:

1. `grep`
2. `awk`
3. `sed`
4. Pipes
5. Redirection
6. Live log monitoring
7. Reading logs and debugging
8. Shell scripting
9. CPU and OS fundamentals
10. User mode and kernel mode
11. System calls
12. Interrupts

## 1. `grep`: Searching Inside Files

`grep` stands for **Global Regular Expression Print**. It searches text for a pattern and prints matching lines.

Example log:

```text
2026-12-11 10:00:01 INFO Server started
2026-12-11 10:00:04 ERROR Database connection failed
2026-12-11 10:00:06 ERROR Authentication failed
```

Find lines containing `ERROR`:

```bash
grep "ERROR" app.log
```

Output:

```text
2026-12-11 10:00:04 ERROR Database connection failed
2026-12-11 10:00:06 ERROR Authentication failed
```

### 1.1 Common `grep` Options

Case-insensitive search:

```bash
grep -i "error" app.log
```

Display matching line numbers:

```bash
grep -n "ERROR" app.log
```

Count matching lines:

```bash
grep -c "ERROR" app.log
```

Print lines that do not match:

```bash
grep -v "INFO" app.log
```

Match multiple patterns:

```bash
grep -E "ERROR|WARNING" app.log
```

Search recursively:

```bash
grep -r "database failed" ./logs/
```

`grep` finds matching lines but does not extract structured fields. Use `awk` for field extraction or calculations.

**Interview answer:**

> `grep` searches file or stream content for a pattern and prints matching lines. Options such as `-i`, `-n`, `-c`, `-v`, and `-r` add case-insensitive, line-number, count, inverse, and recursive behavior.

## 2. `awk`: Processing Fields and Columns

An **awk** program processes text record by record. By default:

- Each line is a record.
- Spaces and tabs separate fields.
- `$1` is the first field.
- `$2` is the second field.
- `$0` is the complete line.

Example `access.log`:

```text
192.168.1.10 GET /login 200
192.168.1.11 POST /payment 500
192.168.1.12 GET /home 200
192.168.1.10 GET /profile 404
```

Print the first field:

```bash
awk '{print $1}' access.log
```

Output:

```text
192.168.1.10
192.168.1.11
192.168.1.12
192.168.1.10
```

Print multiple fields:

```bash
awk '{print $1, $3, $4}' access.log
```

### 2.1 Custom Field Separators

For a comma-separated file:

```text
name,age,city
Arjun,21,Delhi
Rahul,22,Mumbai
Aman,20,Jaipur
```

Use comma as the field separator:

```bash
awk -F ',' '{print $1, $3}' users.csv
```

Output:

```text
name city
Arjun Delhi
Rahul Mumbai
Aman Jaipur
```

### 2.2 Conditional Filtering

Print records whose fourth field equals 500:

```bash
awk '$4 == 500 {print $0}' access.log
```

Print only the IP and URL:

```bash
awk '$4 == 500 {print $1, $3}' access.log
```

### 2.3 Calculations

Count records with status 500:

```bash
awk '$4 == 500 {count++} END {print count+0}' access.log
```

- `count++` increments for each matching record.
- `END` executes after all records are processed.
- `count+0` ensures that zero is printed if no records match.

**Interview answer:**

> `awk` processes structured text record by record. It supports field references, custom separators, conditions, variables and calculations.

## 3. `sed`: Stream Editing

`sed` means **Stream Editor**. It substitutes, deletes or prints selected text from an input stream.

Example file:

```text
Server started
Database connection failed
Server stopped
```

Replace `failed` with `error`:

```bash
sed 's/failed/error/' app.log
```

Syntax:

```text
sed 's/old_text/new_text/' filename
```

By default, only the first matching occurrence on each line is changed.

### 3.1 Global Replacement

Replace every occurrence on a line:

```bash
sed 's/error/warning/g' app.log
```

### 3.2 In-Place Modification

Modify the original file:

```bash
sed -i 's/failed/error/g' app.log
```

`-i` is powerful because it changes the original file. Backups should be considered for important data.

### 3.3 Delete or Print Lines

Delete the third line in output:

```bash
sed '3d' app.log
```

Delete line three from the original file:

```bash
sed -i '3d' app.log
```

Print only line five:

```bash
sed -n '5p' app.log
```

- `-n` suppresses normal output.
- `5p` prints only line five.

### 3.4 `grep`, `awk` and `sed`

| Tool | Main Purpose | Example |
|---|---|---|
| `grep` | Find matching lines | Find `ERROR` lines |
| `awk` | Extract fields or calculate values | Print IP and status code |
| `sed` | Transform or edit text | Replace `failed` with `error` |

**Interview answer:**

> `grep` searches, `awk` extracts and calculates, and `sed` modifies or transforms text.

## 4. Pipes

A **pipe**, represented by `|`, connects the standard output of one command to the standard input of the next command.

Example:

```bash
cat app.log | grep "ERROR"
```

Flow:

```text
cat app.log
    -> stdout
    -> pipe
    -> grep stdin
    -> matching ERROR lines
```

### 4.1 Connecting Multiple Commands

Example:

```bash
grep "ERROR" app.log | awk '{print $1}' | sort | uniq -c
```

Step-by-step:

1. `grep "ERROR" app.log` selects error lines.
2. `awk '{print $1}'` extracts the first field, often an IP address.
3. `sort` arranges identical values together.
4. `uniq -c` counts consecutive identical values.

Example output:

```text
3 192.168.1.10
1 192.168.1.11
1 192.168.1.12
```

### 4.2 Why Sort Before `uniq`

`uniq` counts adjacent duplicate lines. It does not correctly combine duplicates that are separated in the input.

```text
A
B
A
```

This input has three entries, but `A` is not adjacent.

```bash
sort | uniq -c
```

First sorts the data:

```text
A
A
B
```

Then `uniq -c` counts the duplicates.

### 4.3 How Pipes Work

1. The shell creates a pipeline.
2. The first process writes to the pipe.
3. The next process reads from the pipe.
4. Data flows without requiring an intermediate temporary file.

If a pipe buffer is full, a writer may wait. If it is empty, a reader may wait.

**Interview answer:**

> A pipe connects the standard output of one process to the standard input of another process. It allows multiple commands to process data as a stream.

## 5. Redirection

Redirection controls where a process sends or receives data.

### 5.1 Standard Streams

| Stream | Number | Purpose |
|---|---:|---|
| `stdin` | 0 | Standard input |
| `stdout` | 1 | Normal output |
| `stderr` | 2 | Error output |

Example:

```bash
python3 app.py
```

- Keyboard input may use `stdin`.
- Normal print output uses `stdout`.
- Error messages use `stderr`.

### 5.2 Overwrite Output with `>`

```bash
echo "Hello Linux" > output.txt
```

This writes to `output.txt` and overwrites existing content.

```bash
echo "First" > output.txt
echo "Second" > output.txt
```

The file contains only:

```text
Second
```

### 5.3 Append Output with `>>`

```bash
echo "First" > output.txt
echo "Second" >> output.txt
```

The file contains:

```text
First
Second
```

### 5.4 File as Input with `<`

```bash
sort < names.txt
```

This sends `names.txt` content to `sort` as standard input.

### 5.5 Redirect Errors with `2>`

```bash
ls /nonexistent-folder 2> error.log
```

The error is written to `error.log` instead of the terminal.

### 5.6 Combine stdout and stderr with `2>&1`

```bash
python3 app.py > output.log 2>&1
```

1. `> output.log` redirects stdout to `output.log`.
2. `2>&1` redirects stderr to stdout's current destination.
3. Normal output and errors are written to the same file.

Redirections are processed from left to right. This command differs:

```bash
python3 app.py 2>&1 > output.log
```

Here stderr is first connected to the current stdout destination, before stdout is redirected to the file.

### 5.7 Discard Output with `/dev/null`

Discard normal output:

```bash
command > /dev/null
```

Discard both normal output and errors:

```bash
command > /dev/null 2>&1
```

**Interview answer:**

> `>` overwrites, `>>` appends, `<` provides file input, `2>` redirects errors, and `2>&1` combines stderr with stdout.

## 6. Log Monitoring

Logs are records of application or operating-system events.

Example:

```text
10:00:01 INFO Server started
10:00:05 INFO User connected
10:00:08 WARNING Slow response
10:00:10 ERROR Database timeout
```

Logs can show startup events, errors, request failures, database problems and external API failures.

### 6.1 `tail`: Read the Last Lines

Display the last ten lines:

```bash
tail app.log
```

Display the last twenty lines:

```bash
tail -n 20 app.log
```

### 6.2 `tail -f`: Live Monitoring

```bash
tail -f app.log
```

This waits at the end of the file and displays new lines as they are appended.

Exit with `Ctrl+C`.

`tail -F` is also useful when a log file is rotated or recreated, because it attempts to continue following the filename.

Example workflow:

Terminal 1:

```bash
tail -f app.log
```

Terminal 2:

```bash
echo "ERROR New database failure" >> app.log
```

The new line appears automatically in the first terminal.

### 6.3 `less`: Read Large Files

```bash
less app.log
```

Useful keys:

| Key | Action |
|---|---|
| `Space` | Next page |
| `b` | Previous page |
| `g` | Beginning |
| `G` | End |
| `/ERROR` | Search for `ERROR` |
| `n` | Next match |
| `q` | Exit |

Use `tail -f` for live monitoring and `less` for interactive reading and searching.

## 7. Real-World Log Debugging

Consider this simplified access log:

```text
10:00:01 192.168.1.10 GET /home 200 40
10:00:02 192.168.1.11 POST /payment 500 1200
10:00:03 192.168.1.12 GET /profile 200 80
10:00:04 192.168.1.11 POST /payment 500 1500
10:00:05 192.168.1.10 GET /home 200 30
10:00:06 192.168.1.13 POST /payment 503 2000
```

Fields:

| Field | Meaning |
|---|---|
| `$1` | Time |
| `$2` | IP address |
| `$3` | HTTP method |
| `$4` | URL |
| `$5` | Status code |
| `$6` | Response time in milliseconds |

Find failed requests:

```bash
awk '$5 >= 500' access.log
```

Extract failed-request IP addresses:

```bash
awk '$5 >= 500 {print $2}' access.log
```

Count unique failed-request IP addresses:

```bash
awk '$5 >= 500 {print $2}' access.log | sort | uniq -c
```

Sort by slowest response time:

```bash
sort -k6,6nr access.log
```

- `-k6,6` selects field six.
- `-n` uses numeric sorting.
- `-r` reverses the order.

Monitor live errors:

```bash
tail -f app.log | grep "ERROR"
```

Real production logs may use JSON, quoted fields or variable formats. In those cases, a JSON parser or log analysis tool may be more appropriate.

## 8. Shell Scripting Basics

A shell is a command interpreter that connects the user to operating-system programs.

Common shells include Bash, Zsh, Fish and POSIX `sh`. This guide uses Bash examples.

A **shell script** is a text file containing commands executed in sequence.

Example `hello.sh`:

```bash
#!/bin/bash

echo "Hello Linux"
echo "Learning Shell Scripting"
pwd
```

Run it:

```bash
bash hello.sh
```

### 8.1 Shebang

```bash
#!/bin/bash
```

The **shebang** tells the operating system which interpreter should execute the script.

### 8.2 Variables

```bash
name="Arjun"
echo "Hello $name"
```

Output:

```text
Hello Arjun
```

Do not place spaces around `=`:

```bash
name="Arjun"
```

Not:

```bash
name = "Arjun"
```

### 8.3 User Input

```bash
echo "Enter your name:"
read name
echo "Welcome $name"
```

`read` receives input from the user.

### 8.4 If-Else

```bash
status=500

if [ "$status" -ge 500 ]; then
    echo "Server error"
else
    echo "Request successful"
fi
```

- `-ge` means greater than or equal.
- `then` starts the true branch.
- `else` starts the false branch.
- `fi` ends the if statement.

### 8.5 Loops

Print one through five:

```bash
for i in {1..5}
do
    echo "$i"
done
```

Process log files:

```bash
for file in *.log
do
    echo "Processing $file"
done
```

### 8.6 Command Substitution

```bash
current_dir=$(pwd)
echo "$current_dir"
```

`$(...)` executes the command and stores its output.

### 8.7 Executable Scripts

Give the script execute permission:

```bash
chmod +x hello.sh
./hello.sh
```

Running it with `bash hello.sh` does not require executable permission, but the file must be readable.

### 8.8 Exit Status and Error Handling

Commands return an exit status:

- `0` indicates success.
- A non-zero value usually indicates failure.

```bash
ls /home
echo $?
```

`$?` contains the previous command's exit status.

`set -e` makes a script exit on some command failures. It should be used carefully because shell error handling has more complex edge cases.

**Interview answer:**

> A shell script is a sequence of shell commands stored in a file. It may contain variables, input, conditions, loops, command substitution and executable permissions.

## 9. CPU and Operating System Basics

### 9.1 CPU

The **CPU** executes instructions. It commonly performs a fetch-decode-execute cycle:

1. Fetch an instruction.
2. Decode the instruction.
3. Execute the instruction.

Python source code is not executed directly as CPU instructions. The Python interpreter processes the source and invokes machine-level operations.

Example:

```python
a = 10
b = 20
c = a + b
```

The Python runtime eventually reduces the addition to operations supported by the interpreter and underlying hardware.

### 9.2 CPU Cores

A core is an independent processing unit.

- A single-core CPU has one processing core.
- A quad-core CPU has four cores.
- An octa-core CPU has eight cores.

Multiple cores allow parallel execution opportunities, but application performance still depends on workload, synchronization, memory access and I/O.

### 9.3 CPU-Bound and I/O-Bound Work

A **CPU-bound** task spends most of its time computing.

Examples:

- Heavy mathematical calculations
- Image processing
- Large data transformations
- Numerical simulation

An **I/O-bound** task spends most of its time waiting for external operations.

Examples:

- Database queries
- Network requests
- API calls
- File reads

| Type | Primary Wait | Common Python Strategy |
|---|---|---|
| CPU-bound | CPU computation | Multiprocessing or native parallel libraries |
| I/O-bound | I/O completion | Threading or asyncio |

### 9.4 OS Responsibilities

The operating system manages hardware and applications.

It controls:

- CPU scheduling
- Memory management
- Process management
- Filesystems
- Device and I/O access
- Permissions and security

For example, if browser, editor and Python server processes run together, the OS decides when they receive CPU time and memory and how they access files and devices.

## 10. User Mode and Kernel Mode

Applications should not directly manipulate protected hardware or memory.

Direct access could:

- Crash the system.
- Corrupt another process.
- Bypass security controls.
- Damage hardware state.

Most processors provide privilege levels.

### 10.1 User Mode

Normal applications run in **user mode**.

Examples:

- Python applications
- Browsers
- Text editors
- Development tools

User-mode code cannot normally perform privileged hardware operations. It requests OS services through controlled interfaces.

### 10.2 Kernel Mode

The operating-system kernel runs in **kernel mode**.

It can perform privileged work such as:

- CPU scheduling
- Memory management
- Device control
- Filesystem operations
- Low-level I/O

Conceptual flow:

```text
User mode application
        |
        v
System-call interface
        |
        v
Kernel mode
        |
        v
Privileged OS operation
```

Only operations requiring kernel services need this privilege transition. A normal Python loop does not switch to kernel mode for every statement.

**Interview answer:**

> User mode restricts application privileges. Kernel mode allows the operating system to perform privileged hardware and resource-management operations.

## 11. System Calls

A **system call** is a controlled mechanism through which user-mode code requests an operating-system service.

Example:

```python
with open("data.txt", "r") as file:
    content = file.read()
```

Conceptually:

1. Python's `open()` function is called.
2. Python invokes the OS-specific runtime or library interface.
3. Linux receives a system-call request such as `openat()`.
4. The kernel validates the path and permissions.
5. The kernel establishes file access.
6. A file descriptor is returned.
7. Python creates a file object for application use.

`open()` is a Python API, not the name of the underlying Linux system call. Linux implementations commonly reach `openat()`.

### 11.1 Common System Calls

| System Call | Purpose |
|---|---|
| `openat()` | Open a file or directory |
| `read()` | Read data |
| `write()` | Write data |
| `close()` | Close a file descriptor |
| `fork()` | Create a child process |
| `execve()` | Execute a program |
| `wait4()` | Wait for child process status |
| `getpid()` | Retrieve the current process ID |

Python applications normally use library functions rather than invoking these low-level calls directly.

### 11.2 File Descriptor

A **file descriptor** is an integer handle identifying an open resource owned by a process.

Common descriptors:

| Number | Meaning |
|---:|---|
| 0 | Standard input |
| 1 | Standard output |
| 2 | Standard error |

Opening an additional file may return descriptor `3` or another available integer. Subsequent `read()` and `write()` calls use that descriptor.

Conceptual flow:

```text
Python application
    -> open("data.txt")
    -> runtime/OS library
    -> openat() system call
    -> kernel validation
    -> file descriptor
    -> Python file object
```

### 11.3 Why System Calls Have Overhead

A system call changes from user mode to kernel mode and returns to user mode after the kernel performs its work.

This includes:

- Privilege transition
- Kernel validation
- Resource lookup
- Context-management overhead

Not every system call is extremely slow, but repeated unnecessary calls can reduce performance.

For example, writing one character at a time is usually less efficient than buffering and writing a larger block.

**Interview answer:**

> A system call is a controlled request from user code to the kernel for an OS service, such as opening a file, reading data or creating a process.

## 12. Interrupts

An **interrupt** is a mechanism that makes the CPU respond to an event requiring attention.

Examples:

- Timer events
- Keyboard input
- Disk I/O completion
- Network packet arrival

Conceptual flow:

```text
CPU executes instructions
        |
        v
An interrupt occurs
        |
        v
CPU pauses current execution
        |
        v
Interrupt handling runs
        |
        v
Previous work resumes
```

### 12.1 Interrupt vs. System Call

| Interrupt | System Call |
|---|---|
| Event-driven | Application-requested |
| Often caused by hardware or software events | Explicit user-mode request for a kernel service |
| CPU/kernel handles the event | Kernel performs the requested operation |
| Example: keyboard or timer interrupt | Example: `read()` or `write()` |

### 12.2 Interrupt vs. Signal

| Interrupt | Signal |
|---|---|
| CPU/OS event mechanism | Process-level notification |
| Can originate from hardware or software | Sent by the OS or another process |
| Handled at interrupt or kernel level | Handled by a process or default process behavior |
| Example: keyboard hardware interrupt | Example: SIGINT |

Pressing Ctrl+C may begin with a keyboard hardware interrupt. The operating system and terminal processing then deliver SIGINT to the foreground process.

An interrupt and a signal are related in this scenario but are not the same mechanism.

## 13. Quick Revision

| Topic | One-line Meaning |
|---|---|
| `grep` | Searches lines matching a pattern |
| `awk` | Processes text fields and performs calculations |
| `sed` | Substitutes or deletes text |
| Pipe `|` | Sends stdout of one command to stdin of another |
| `>` | Overwrites output file |
| `>>` | Appends output |
| `2>` | Redirects stderr |
| `2>&1` | Sends stderr to stdout's destination |
| `/dev/null` | Discards output |
| `tail -f` | Follows appended log data live |
| `less` | Interactive file and log reader |
| Shell | Interprets and executes commands |
| Shell script | Stores commands for sequential execution |
| Shebang | Specifies the script interpreter |
| CPU-bound | Task spends most time computing |
| I/O-bound | Task spends most time waiting for I/O |
| User mode | Restricted application execution |
| Kernel mode | Privileged operating-system execution |
| System call | Controlled request to the kernel |
| File descriptor | Integer handle for an open process resource |
| Interrupt | Event that causes CPU attention |
| Signal | Process-level notification |