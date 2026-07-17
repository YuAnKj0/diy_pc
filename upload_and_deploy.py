"""上传 DIY 装机系统项目到虚拟机并部署。

使用 paramiko 通过 SSH/SFTP 完成：
1. 打包本地项目为 tar.gz
2. SFTP 上传到虚拟机
3. SSH 执行解压与部署
"""
import os
import sys
import stat
import tarfile
import time
import io

import paramiko

# 虚拟机连接配置
HOST = "192.168.183.128"
PORT = 22
USER = "root"
PASSWORD = "root"

# 本地项目目录与远程目录
LOCAL_PROJECT = r"C:\Users\ykj\WorkBuddy\2026-07-18-00-37-58\diy_pc"
REMOTE_DIR = "/root/diy_pc"
ARCHIVE_NAME = "diy_pc.tar.gz"
LOCAL_ARCHIVE = os.path.join(os.path.dirname(LOCAL_PROJECT), ARCHIVE_NAME)


def log(msg: str) -> None:
    """带前缀的日志输出。"""
    print(f"[部署] {msg}", flush=True)


def create_archive() -> None:
    """将项目目录打包为 tar.gz。"""
    log(f"打包项目目录: {LOCAL_PROJECT}")
    with tarfile.open(LOCAL_ARCHIVE, "w:gz") as tar:
        for item in os.listdir(LOCAL_PROJECT):
            item_path = os.path.join(LOCAL_PROJECT, item)
            tar.add(item_path, arcname=item)
    size_mb = os.path.getsize(LOCAL_ARCHIVE) / 1024 / 1024
    log(f"打包完成: {ARCHIVE_NAME} ({size_mb:.2f} MB)")


def ssh_connect() -> paramiko.SSHClient:
    """建立 SSH 连接。"""
    log(f"连接虚拟机 {HOST}:{PORT} ...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=15)
    log("SSH 连接成功 ✓")
    return client


def run_remote(client: paramiko.SSHClient, cmd: str, timeout: int = 120) -> int:
    """在远程执行命令并实时打印输出。"""
    log(f"$ {cmd}")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout, get_pty=True)
    while not stdout.channel.exit_status_ready():
        line = stdout.readline()
        if line:
            print(line, end="", flush=True)
        else:
            time.sleep(0.1)
    # 读取剩余输出
    remaining = stdout.read().decode("utf-8", errors="replace")
    if remaining:
        print(remaining, end="", flush=True)
    err = stderr.read().decode("utf-8", errors="replace")
    if err:
        print(err, end="", flush=True)
    exit_code = stdout.channel.exit_status
    log(f"退出码: {exit_code}")
    return exit_code


def upload_archive(client: paramiko.SSHClient) -> None:
    """通过 SFTP 上传压缩包。"""
    log(f"上传 {ARCHIVE_NAME} 到虚拟机 ...")
    sftp = client.open_sftp()

    # 确保远程目录存在
    try:
        sftp.mkdir(REMOTE_DIR)
    except IOError:
        pass  # 目录已存在

    remote_archive = f"{REMOTE_DIR}/{ARCHIVE_NAME}"
    sftp.put(LOCAL_ARCHIVE, remote_archive)

    # 验证文件大小
    remote_size = sftp.stat(remote_archive).st_size
    local_size = os.path.getsize(LOCAL_ARCHIVE)
    log(f"上传完成: 本地 {local_size} 字节, 远程 {remote_size} 字节 ✓")
    sftp.close()


def upload_deploy_script(client: paramiko.SSHClient) -> None:
    """单独上传 deploy.sh 并赋予执行权限。"""
    log("上传部署脚本 deploy.sh ...")
    sftp = client.open_sftp()
    local_deploy = os.path.join(LOCAL_PROJECT, "deploy.sh")
    remote_deploy = f"{REMOTE_DIR}/deploy.sh"
    sftp.put(local_deploy, remote_deploy)
    sftp.chmod(remote_deploy, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
    sftp.close()
    log("部署脚本上传完成 ✓")


def main() -> None:
    """主流程：打包 -> 上传 -> 解压 -> 部署。"""
    # 步骤1: 打包
    create_archive()

    # 步骤2: SSH 连接
    client = ssh_connect()

    try:
        # 步骤3: 上传压缩包与部署脚本
        upload_archive(client)
        upload_deploy_script(client)

        # 步骤4: 远程解压
        log("解压项目文件...")
        run_remote(client, f"cd {REMOTE_DIR} && tar -xzf {ARCHIVE_NAME} -C . && ls -la")

        # 步骤5: 检查 Docker 环境
        log("检查远程 Docker 环境...")
        run_remote(client, "docker --version && docker compose version")

        # 步骤6: 查找 MySQL 容器
        log("查找 MySQL 容器...")
        run_remote(client, 'docker ps --format "{{.Names}}\t{{.Image}}\t{{.Ports}}" | grep -i mysql')

        log("上传与解压完成，准备部署。")

    finally:
        client.close()
        log("SSH 连接已关闭。")


if __name__ == "__main__":
    main()
