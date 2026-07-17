"""检查虚拟机 Docker 环境：可用镜像、镜像源配置。"""
import time
import paramiko

HOST = "192.168.183.128"
PORT = 22
USER = "root"
PASSWORD = "root"


def run_remote(client, cmd):
    print(f"$ {cmd}", flush=True)
    stdin, stdout, stderr = client.exec_command(cmd, timeout=30, get_pty=True)
    out = stdout.read().decode("utf-8", errors="replace")
    print(out, flush=True)
    return stdout.channel.exit_status


def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=15)

    # 查看本地已有镜像
    run_remote(client, "docker images")

    # 查看 Docker daemon 配置（镜像源）
    run_remote(client, "cat /etc/docker/daemon.json 2>/dev/null || echo '无 daemon.json'")

    # 测试拉取 python:3.12-slim
    run_remote(client, "docker pull python:3.12-slim 2>&1 | tail -5")

    # 测试拉取 nginx:alpine
    run_remote(client, "docker pull nginx:alpine 2>&1 | tail -5")

    # 测试拉取 node:22-alpine
    run_remote(client, "docker pull node:22-alpine 2>&1 | tail -5")

    client.close()


if __name__ == "__main__":
    main()
