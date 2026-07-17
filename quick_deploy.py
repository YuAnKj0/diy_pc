"""快速重新部署：上传新Dockerfile并构建启动（数据库已初始化，前端已上传）。"""
import os
import time
import paramiko

HOST = "192.168.183.128"
PORT = 22
USER = "root"
PASSWORD = "root"
REMOTE_DIR = "/root/diy_pc"

LOCAL_BACKEND = r"C:\Users\ykj\WorkBuddy\2026-07-18-00-37-58\diy_pc\backend"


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
            time.sleep(0.5)
    remaining = stdout.read().decode("utf-8", errors="replace")
    if remaining:
        print(remaining, end="", flush=True)
    code = stdout.channel.exit_status
    log(f"退出码: {code}")
    return code


def main():
    log(f"连接虚拟机 {HOST}...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=15)
    log("SSH 连接成功 ✓")

    try:
        # 上传新的后端 Dockerfile
        log("上传优化的后端 Dockerfile...")
        sftp = client.open_sftp()
        sftp.put(os.path.join(LOCAL_BACKEND, "Dockerfile"), f"{REMOTE_DIR}/backend/Dockerfile")
        sftp.close()
        log("Dockerfile 上传完成 ✓")

        # 停止旧容器和构建
        log("停止旧容器...")
        run_remote(client, f"cd {REMOTE_DIR} && docker compose down --remove-orphans 2>/dev/null; true")

        # 清理旧构建缓存
        log("清理旧构建...")
        run_remote(client, "docker builder prune -f 2>/dev/null; true")

        # 构建后端镜像（单独构建，使用 --progress=plain 减少输出）
        log("=" * 50)
        log("构建后端镜像（使用预编译wheel，无需gcc）")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose build backend --progress=plain 2>&1 | tail -30", timeout=600)

        # 构建前端镜像
        log("=" * 50)
        log("构建前端镜像")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose build frontend --progress=plain 2>&1 | tail -15", timeout=300)

        # 启动服务
        log("=" * 50)
        log("启动 Docker 服务")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose up -d")

        # 等待启动
        log("等待服务启动...")
        time.sleep(12)

        # 查看状态
        log("=" * 50)
        log("容器状态")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose ps")

        # 后端日志
        log("=" * 50)
        log("后端日志")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose logs --tail=30 backend")

        # 健康检查
        log("=" * 50)
        log("健康检查")
        log("=" * 50)
        run_remote(client, "curl -sf http://localhost:8000/health && echo '' || echo '后端未就绪'")
        run_remote(client, 'curl -sf http://localhost:8000/api/v1/categories 2>/dev/null | head -c 300 && echo "" || echo "API未就绪"')
        run_remote(client, "curl -sI http://localhost/ | head -5")

        log("=" * 50)
        log("快速部署完成！")
        log("=" * 50)

    finally:
        client.close()
        log("SSH 连接已关闭。")


if __name__ == "__main__":
    main()
