import subprocess

def run_command(cmd:list[str],time:int=5) -> subprocess.CompletedProcess:
    try:
        cmd_result = subprocess.run(cmd, capture_output=True, text=True, timeout=time)
        return cmd_result
    except subprocess.TimeoutExpired:
        print("The command timed out")
        return subprocess.CompletedProcess(
            args=cmd, returncode=124, stdout="", stderr="Command timed out"
        )
    except FileNotFoundError:
        print("The command is either not found or not installed")
        return subprocess.CompletedProcess(
            args=cmd, returncode=127, stdout="", stderr="Command not found"
        )

def get_memory_summary()->dict[str,int]:
    memory_command = run_command(["free","-m"])
    memory_result = memory_command.stdout
    if memory_command.returncode != 0:
        print(f"the command execution is failed due to error code: {memory_command.returncode}")
    lines = memory_result.strip().split("\n")
    formatted_stats = lines[1].split()
    return {
        "total_mb": int(formatted_stats[1]),
        "used_mb": int(formatted_stats[2]),
        "free_mb": int(formatted_stats[3]),
        "available_mb": int(formatted_stats[6])
    }

def get_disk_summary(mount_point: str = "/")->dict[str,str]:
    disk_command = run_command(["df","-h",mount_point])
    disk_result = disk_command.stdout
    if disk_command.returncode != 0:
        print(f"the command execution is failed due to error code: {disk_command.returncode}")
    lines = disk_result.strip().split("\n")
    formatted_stats = lines[1].split()
    return {
        "filesystem": formatted_stats[0],
        "total_size": formatted_stats[1],
        "used": formatted_stats[2],
        "free": formatted_stats[3],
        "used_percent": formatted_stats[4],
        "mountpoint": formatted_stats[5],
    }

def get_top_processes(limit:int=5)->list[str]:
    processes_command = run_command(["ps", "-eo", "pid,%cpu,%mem,comm", "--sort=-%cpu"])
    processes_result = processes_command.stdout.strip().split("\n")
    return list(processes_result[:limit+1])

def main():
    print(get_memory_summary())
    run_command(["hehhee"])
    print(get_disk_summary())
    print(get_top_processes())

if __name__ == "__main__":
    main()
