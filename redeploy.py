"""重新部署：上传更新文件+dist，初始化数据库，拉取镜像，构建启动。"""
import os
import time
import tarfile
import paramiko

HOST = "192.168.183.128"
PORT = 22
USER = "root"
PASSWORD = "root"
REMOTE_DIR = "/root/diy_pc"

LOCAL_PROJECT = r"C:\Users\ykj\WorkBuddy\2026-07-18-00-37-58\diy_pc"
ARCHIVE_NAME = "diy_pc_v2.tar.gz"
LOCAL_ARCHIVE = os.path.join(os.path.dirname(LOCAL_PROJECT), ARCHIVE_NAME)


def log(msg):
    print(f"[部署] {msg}", flush=True)


def run_remote(client, cmd, timeout=600):
    log(f"$ {cmd}")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout, get_pty=True)
    while not stdout.channel.exit_status_ready():
        line = stdout.readline()
        if line:
            print(line, end="", flush=True)
        else:
            time.sleep(0.3)
    remaining = stdout.read().decode("utf-8", errors="replace")
    if remaining:
        print(remaining, end="", flush=True)
    code = stdout.channel.exit_status
    log(f"退出码: {code}")
    return code


def create_archive():
    log("打包项目（含 dist/）...")
    with tarfile.open(LOCAL_ARCHIVE, "w:gz") as tar:
        for item in os.listdir(LOCAL_PROJECT):
            if item in ("node_modules", "upload_and_deploy.py", "remote_deploy.py", "check_env.py"):
                continue
            item_path = os.path.join(LOCAL_PROJECT, item)
            tar.add(item_path, arcname=item)
    size_mb = os.path.getsize(LOCAL_ARCHIVE) / 1024 / 1024
    log(f"打包完成: {ARCHIVE_NAME} ({size_mb:.2f} MB)")


def main():
    create_archive()

    log(f"连接虚拟机 {HOST}...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=15)
    log("SSH 连接成功 ✓")

    try:
        # 上传压缩包
        log("上传压缩包...")
        sftp = client.open_sftp()
        try:
            sftp.mkdir(REMOTE_DIR)
        except IOError:
            pass
        sftp.put(LOCAL_ARCHIVE, f"{REMOTE_DIR}/{ARCHIVE_NAME}")
        sftp.close()
        log("上传完成 ✓")

        # 解压
        log("解压文件...")
        run_remote(client, f"cd {REMOTE_DIR} && tar -xzf {ARCHIVE_NAME} -C . && echo '解压完成' && ls -la frontend/dist/")

        # 步骤1: 重新初始化数据库
        log("=" * 50)
        log("步骤1: 重新初始化数据库（DROP + CREATE）")
        log("=" * 50)
        run_remote(
            client,
            f'docker exec -i mysql mysql -u root -p"Ykj123456.@MySQL" < {REMOTE_DIR}/init.sql',
        )

        # 验证数据
        log("验证数据...")
        run_remote(
            client,
            'docker exec mysql mysql -u root -p"Ykj123456.@MySQL" -e "USE diy_pc; SELECT COUNT(*) AS categories FROM categories; SELECT COUNT(*) AS components FROM components; SELECT COUNT(*) AS builds FROM builds; SELECT COUNT(*) AS build_items FROM build_items;"',
        )

        # 步骤2: 拉取 python:3.12-slim 镜像
        log("=" * 50)
        log("步骤2: 拉取 python:3.12-slim 镜像（可能需要几分钟）")
        log("=" * 50)
        run_remote(client, "docker pull python:3.12-slim 2>&1 | tail -10", timeout=600)

        # 步骤3: 构建并启动
        log("=" * 50)
        log("步骤3: 构建并启动 Docker 服务")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose down --remove-orphans 2>/dev/null; true")
        run_remote(client, f"cd {REMOTE_DIR} && docker compose build", timeout=600)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose up -d")

        # 步骤4: 等待启动
        log("等待服务启动...")
        time.sleep(15)

        # 步骤5: 容器状态
        log("=" * 50)
        log("步骤5: 容器状态")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose ps")

        # 步骤6: 后端日志
        log("=" * 50)
        log("步骤6: 后端日志")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose logs --tail=30 backend")

        # 步骤7: 健康检查
        log("=" * 50)
        log("步骤7: 健康检查")
        log("=" * 50)
        run_remote(client, "curl -sf http://localhost:8000/health && echo '' || echo '后端未就绪'")
        run_remote(client, "curl -sf http://localhost:8000/api/v1/categories | python3 -m json.tool 2>/dev/null | head -20 || echo 'API 未就绪'")
        run_remote(client, "curl -sI http://localhost/ | head -5")

        log("=" * 50)
        log("部署完成！")
        log("=" * 50)

    finally:
        client.close()
        log("SSH 连接已关闭。")


if __name__ == "__main__":
    main()
