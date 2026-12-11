# Week 4 - Day 5: Linux Filesystem and Command-Line Fundamentals

This guide explains the Linux concepts and commands covered in this lesson:

1. Linux filesystem
2. Linux commands for navigation and search
3. Linux permissions
4. Processes and PIDs
5. Foreground and background processes
6. Linux signals
7. Environment variables

## 1. Linux Filesystem

A **filesystem** organizes and locates files and directories on storage devices.

Linux uses a hierarchical tree structure that begins at the root directory `/`.

```text
/
├── bin
├── etc
├── home
├── root
├── tmp
├── usr
└── var
```

Unlike Windows, Linux normally uses one root directory instead of separate drive letters such as `C:\` and `D:\`. Physical disks or partitions can be **mounted** inside this directory tree.

### 1.1 Important Directories

| Directory | Purpose |
|---|---|
| `/` | Root of the entire filesystem |
| `/home` | Personal directories for normal users |
| `/root` | Home directory of the root user |
| `/etc` | System and application configuration files |
| `/var` | Variable data such as logs |
| `/var/log` | System and application log files |
| `/tmp` | Temporary files |
| `/usr/bin` | Many installed user commands |
| `/bin` | Essential system commands |

Example user directory:

```text
/home/arjun
```

Example project directory:

```text
/home/arjun/projects/socket-server-monitor
```

**Interview answer:**

> The Linux filesystem is a hierarchical directory tree rooted at `/`. Directories such as `/etc`, `/var`, `/home`, `/tmp`, and `/usr` separate configuration, data, user files, temporary files, and installed software.

## 2. Navigation and Search Commands

### 2.1 `pwd`: Print Working Directory

`pwd` prints the complete path of the current directory.

```bash
pwd
```

Example output:

```text
/home/arjun/projects
```

Use `pwd` when you need to confirm where the terminal is currently operating.

### 2.2 `ls`: List Directory Contents

List visible entries:

```bash
ls
```

List hidden and visible entries:

```bash
ls -a
```

List entries with detailed information:

```bash
ls -l
```

Combine options:

```bash
ls -la
```

Example detailed output:

```text
-rw-r--r-- 1 arjun arjun 1200 README.md
drwxr-xr-x 2 arjun arjun 4096 server
```

The first entry is a regular file. The second entry is a directory.

### 2.3 `cd`: Change Directory

Change to an absolute path:

```bash
cd /home/arjun/projects
```

Change to a directory relative to the current location:

```bash
cd server
```

Move one directory level upward:

```bash
cd ..
```

Move to the current user's home directory:

```bash
cd ~
```

Move to the previous directory:

```bash
cd -
```

### 2.4 Absolute and Relative Paths

An **absolute path** starts from the root `/`.

```text
/home/arjun/projects/app/main.py
```

A **relative path** starts from the current working directory.

If the current directory is `/home/arjun/projects`, this relative path refers to the same file:

```text
app/main.py
```

| Absolute Path | Relative Path |
|---|---|
| Starts with `/` | Starts relative to the current directory |
| Does not depend on the current location | Depends on the current location |
| Fully specifies a location | Specifies a location from the current location |

### 2.5 `find`: Search for Files

Search the current directory for a specific filename:

```bash
find . -name "signals_demo.py"
```

This command means:

- `find`: Search the filesystem.
- `.`: Start in the current directory.
- `-name`: Match an exact filename.
- `signals_demo.py`: The filename pattern.

Find all Python files:

```bash
find . -name "*.py"
```

Search case-insensitively:

```bash
find . -iname "readme.md"
```

Use `find` to locate files, directories and specific filename patterns in large projects.

## 3. Linux Permissions

Linux permissions control who can read, modify or execute files and directories.

### 3.1 Basic Permissions

| Symbol | Permission | Meaning |
|---|---|---|
| `r` | Read | Read file content or list directory entries |
| `w` | Write | Modify file content or create/delete directory entries |
| `x` | Execute | Execute a file or traverse a directory |

For directories:

- `r` allows listing names.
- `w` allows creating, deleting or renaming entries.
- `x` allows traversing to access entries.

### 3.2 Owner, Group and Others

Every file or directory has:

- **Owner:** The user who owns it.
- **Group:** The associated group.
- **Others:** All remaining users.

Example permission string:

```text
-rwxr-xr--
```

Breakdown:

```text
-  rwx  r-x  r--
|  ---  ---  ---
|   |    |    |
|   |    |    └── Others
|   |    └─────── Group
|   └──────────── Owner
└──────────────── File type
```

- `-`: Regular file
- `d`: Directory
- `l`: Symbolic link

Decode:

```text
Owner: read, write, execute
Group: read, execute
Others: read only
```

### 3.3 Numeric Permissions

Linux represents permissions numerically:

| Permission | Value |
|---|---:|
| `r` | 4 |
| `w` | 2 |
| `x` | 1 |

Values are added for each category:

| Symbolic | Numeric |
|---|---:|
| `rwx` | 7 |
| `rw-` | 6 |
| `r-x` | 5 |
| `r--` | 4 |

Examples:

```text
rwxr-xr-x = 755
rw-r--r-- = 644
rw------- = 600
rwxr-xr-- = 754
```

### 3.4 `chmod`: Change Permissions

Numeric example:

```bash
chmod 755 script.sh
```

Permissions:

- Owner: `rwx`
- Group: `r-x`
- Others: `r-x`

```bash
chmod 644 notes.txt
```

Permissions:

- Owner: `rw-`
- Group: `r--`
- Others: `r--`

Symbolic syntax:

```bash
chmod u+x script.sh
```

Add execute permission for the owner.

```bash
chmod g-w notes.txt
```

Remove write permission from the group.

```bash
chmod o-r notes.txt
```

Remove read permission from others.

Practical example:

```bash
chmod +x script.sh
./script.sh
```

The first command adds execute permission. The second command executes the script.

**Interview answer:**

> Linux permissions are grouped into owner, group and others. Read, write and execute correspond to numeric values 4, 2 and 1, while `chmod` changes these permissions.

## 4. Linux Processes

A **process** is a running instance of a program.

Example:

```bash
python3 server.py
```

Here:

- `server.py` is the program source file.
- The running Python instance is a process.
- The operating system assigns it a process ID.

Running the program twice creates two processes with separate PIDs.

### 4.1 PID: Process ID

A **PID** is a unique numeric process identifier assigned by the operating system.

Example:

```text
PID    COMMAND
1024   python3 server.py
2056   python3 worker.py
3100   sleep 1000
```

Python can display the current process ID:

```python
import os

print(os.getpid())
```

### 4.2 `ps`: Process Status

Display processes associated with the current terminal:

```bash
ps
```

Display all processes:

```bash
ps aux
```

Important columns include:

| Column | Meaning |
|---|---|
| `USER` | Process owner |
| `PID` | Process ID |
| `%CPU` | CPU usage |
| `%MEM` | Memory usage |
| `STAT` | Process state |
| `COMMAND` | Command that started the process |

Find running Python processes:

```bash
ps aux | grep python
```

The `|` symbol sends the output of `ps aux` to `grep`.

### 4.3 `top`: Live Process Monitoring

`top` continuously refreshes system and process information:

```bash
top
```

It shows:

- CPU usage
- Memory usage
- Running processes
- PIDs
- Process states
- Top resource-consuming processes

Press `q` to exit.

| `ps` | `top` |
|---|---|
| Snapshot | Continuously refreshing |
| One-time inspection | Live monitoring |
| Useful for filtering specific processes | Useful for overall system activity |

### 4.4 Foreground Processes

A foreground process stays attached to the terminal.

```bash
python3 server.py
```

The terminal waits for the process to complete or stop. The shell generally cannot execute another normal command in that terminal until control returns.

### 4.5 Background Processes

Append `&` to start a command in the background:

```bash
python3 server.py &
```

The shell may return output such as:

```text
[1] 12345
```

- `1` is the shell job number.
- `12345` is the process ID.

Useful shell commands:

```bash
jobs
```

Lists jobs started in the current shell.

```bash
fg
```

Moves the current background job to the foreground.

```bash
bg
```

Resumes a stopped job in the background.

## 5. Linux Signals

A **signal** is an asynchronous notification sent to a process.

Signals can originate from:

- The operating system
- Another process
- A user in the terminal

Example:

```text
User presses Ctrl+C
    -> OS sends SIGINT
    -> Process receives interruption notification
```

### 5.1 Important Signals

| Signal | Number | Purpose |
|---|---:|---|
| SIGHUP | 1 | Terminal hangup notification |
| SIGINT | 2 | Interrupt request |
| SIGKILL | 9 | Forced termination |
| SIGTERM | 15 | Graceful termination request |
| SIGUSR1 | 10* | User-defined signal |

SIGUSR1's exact number can differ by platform, even though 10 is common on Linux.

### 5.2 Sending a Signal with `kill`

Although `kill` is commonly associated with termination, it actually sends a signal.

```bash
kill 12345
```

The default signal is SIGTERM.

Send a specific signal:

```bash
kill -TERM 12345
```

Send SIGKILL:

```bash
kill -9 12345
```

Named and numeric forms:

```bash
kill -SIGINT 1234
kill -SIGTERM 1234
kill -SIGKILL 1234

kill -2 1234
kill -15 1234
kill -9 1234
```

### 5.3 SIGTERM vs. SIGKILL

SIGTERM:

- Asks a process to terminate.
- Can be caught and handled.
- Allows cleanup, file closing and connection release.

SIGKILL:

- Forces immediate termination.
- Cannot be caught or ignored.
- Does not allow cleanup code to execute.

Recommended practice:

```text
1. Send SIGTERM.
2. Wait for the process to exit.
3. Use SIGKILL only when necessary.
```

### 5.4 Practical Background Process Example

Start a process:

```bash
sleep 1000 &
```

Find the process:

```bash
ps aux | grep sleep
```

Stop it gracefully:

```bash
kill -TERM <PID>
```

Check whether the process exists:

```bash
ps -p <PID>
```

If it exited, it should normally disappear from the process listing.

**Interview answer:**

> The `kill` command sends a signal to a process. SIGTERM requests graceful termination, while SIGKILL forces immediate termination and cannot be handled.

## 6. Environment Variables

An **environment variable** is a named value made available to a process by its execution environment.

Examples:

```text
HOME=/home/arjun
PATH=/usr/local/bin:/usr/bin:/bin
USER=arjun
```

Programs read these values to configure their behavior.

### 6.1 Why Environment Variables Are Useful

Sensitive configuration should not be hardcoded into source code:

```python
password = "my_secret_password"
```

A better approach is:

```python
import os

password = os.getenv("DB_PASSWORD")
```

The same application can use different settings in development, testing and production.

### 6.2 `echo`: Print a Variable

Print the home directory:

```bash
echo $HOME
```

Example output:

```text
/home/arjun
```

Print the current username:

```bash
echo $USER
```

Print the command search path:

```bash
echo $PATH
```

Print all environment variables:

```bash
printenv
```

Print one variable:

```bash
printenv HOME
```

### 6.3 `export`: Set an Environment Variable

Set an exported variable:

```bash
export APP_ENV=development
echo $APP_ENV
```

Output:

```text
development
```

The distinction is important:

```bash
APP_ENV=development
```

Sets a shell variable.

```bash
export APP_ENV=development
```

Exports the variable to the environment inherited by child processes.

### 6.4 Accessing Variables in Python

```python
import os

app_env = os.getenv("APP_ENV")
print(app_env)
```

Set the variable and start Python:

```bash
export APP_ENV=development
python3 app.py
```

If a variable is missing, `os.getenv()` returns `None`:

```python
print(os.getenv("UNKNOWN_VAR"))
```

Provide a default value:

```python
port = os.getenv("PORT", "8000")
```

### 6.5 `PATH`

The `PATH` environment variable lists directories where the shell searches for executable commands.

Example:

```text
PATH=/usr/local/bin:/usr/bin:/bin
```

When the user enters:

```bash
python3
```

the shell searches the `PATH` directories, commonly:

1. `/usr/local/bin`
2. `/usr/bin`
3. `/bin`

It runs the executable when it finds a match.

### 6.6 `which`: Locate an Executable

```bash
which python3
```

Example output:

```text
/usr/bin/python3
```

Other examples:

```bash
which git
which bash
which ls
```

If a command is not found in `PATH`, `which` may print no result.

Note: `which` is not always ideal for shell aliases or functions. Bash provides `type -a` for broader command resolution:

```bash
type -a python3
```

### 6.7 `man`: Read Manual Pages

Linux manual pages provide command documentation.

```bash
man ls
```

```bash
man chmod
```

```bash
man kill
```

Useful navigation keys:

| Key | Action |
|---|---|
| `Space` | Next page |
| `b` | Previous page |
| `/word` | Search forward |
| `q` | Exit |

**Interview answer:**

> Environment variables are key-value configuration values inherited by processes. `PATH` determines where a shell searches for executables.

## 7. Quick Revision

| Topic | One-line Meaning |
|---|---|
| Root `/` | Starting point of the Linux filesystem |
| `/home` | Normal users' home directories |
| `/etc` | Configuration files |
| `/var/log` | Logs |
| `/tmp` | Temporary files |
| `pwd` | Prints current directory |
| `ls` | Lists directory entries |
| `cd` | Changes directory |
| `find` | Searches for files or directories |
| `rwx` | Read, write and execute |
| `755` | Owner has full permissions; group and others can read and execute |
| `644` | Owner can read/write; group and others can read |
| `chmod` | Changes file or directory permissions |
| `PID` | Unique process identifier |
| `ps` | Displays process snapshots |
| `top` | Displays live process activity |
| `&` | Starts a process in the background |
| `jobs` | Lists current shell jobs |
| `kill` | Sends a signal to a process |
| SIGTERM | Requests graceful termination |
| SIGKILL | Forces termination |
| `export` | Adds a variable to the child-process environment |
| `echo $NAME` | Prints an environment variable |
| `os.getenv("NAME")` | Reads an environment variable in Python |
| `PATH` | Directories searched for commands |
| `which` | Locates an executable |
| `man` | Opens command documentation |
