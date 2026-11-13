import subprocess
from typing import Dict, List

def command_spawner(cmd: List[str], time: int = 5) -> subprocess.CompletedProcess:
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=time,
        )
        return proc

    except subprocess.TimeoutExpired as exc:
        return subprocess.CompletedProcess(cmd, 124, stdout="", stderr=str(exc)) #124 is timout signal

    except FileNotFoundError as exc:
        return subprocess.CompletedProcess(cmd, 127, stdout="", stderr=f"not found: {cmd[0]}") #127 is command not found signal

    except OSError as exc:
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr=str(exc)) #1 is error signal

if __name__ == "__main__":
    print("Test command")
    print(command_spawner(["echo","Hello World"]).stdout)
