"""在虚拟机上执行部署：初始化数据库 + 构建启动 Docker 服务。"""
import time
import paramiko

HOST = "192.168.183.128"
PORT = 22
USER = "root"
PASSWORD = "root"
REMOTE_DIR = "/root/diy_pc"


def log(msg: str) -> None:
    print(f"[部署] {msg}", flush=True)


def run_remote(client: paramiko.SSHClient, cmd: str, timeout: int = 300) -> int:
    """在远程执行命令并实时打印输出。"""
    log(f"$ {cmd}")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout, get_pty=True)
    while not stdout.channel.exit_status_ready():
        line = stdout.readline()
        if line:
            print(line, end="", flush=True)
        else:
            time.sleep(0.2)
    remaining = stdout.read().decode("utf-8", errors="replace")
    if remaining:
        print(remaining, end="", flush=True)
    exit_code = stdout.channel.exit_status
    log(f"退出码: {exit_code}")
    return exit_code


def main() -> None:
    log(f"连接虚拟机 {HOST}:{PORT} ...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=PORT, username=USER, password=PASSWORD, timeout=15)
    log("SSH 连接成功 ✓")

    try:
        # 步骤1: 初始化数据库
        log("=" * 50)
        log("步骤1: 初始化数据库 diy_pc")
        log("=" * 50)
        run_remote(
            client,
            f'docker exec -i mysql mysql -u root -p"Ykj123456.@MySQL" < {REMOTE_DIR}/init.sql',
        )

        # 步骤2: 验证数据库表
        log("=" * 50)
        log("步骤2: 验证数据库表")
        log("=" * 50)
        run_remote(
            client,
            'docker exec mysql mysql -u root -p"Ykj123456.@MySQL" -e "USE diy_pc; SHOW TABLES; SELECT COUNT(*) AS categories FROM categories; SELECT COUNT(*) AS components FROM components; SELECT COUNT(*) AS builds FROM builds;"',
        )

        # 步骤3: 构建并启动 Docker 服务
        log("=" * 50)
        log("步骤3: 构建并启动 Docker 服务")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose down --remove-orphans 2>/dev/null; true")
        run_remote(client, f"cd {REMOTE_DIR} && docker compose build --no-cache", timeout=600)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose up -d")

        # 步骤4: 等待服务启动
        log("=" * 50)
        log("步骤4: 等待服务启动...")
        log("=" * 50)
        time.sleep(15)

        # 步骤5: 查看容器状态
        log("=" * 50)
        log("步骤5: 查看容器状态")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose ps")

        # 步骤6: 查看后端日志
        log("=" * 50)
        log("步骤6: 查看后端启动日志")
        log("=" * 50)
        run_remote(client, f"cd {REMOTE_DIR} && docker compose logs --tail=30 backend")

        # 步骤7: 健康检查
        log("=" * 50)
        log("步骤7: 健康检查")
        log("=" * 50)
        run_remote(client, "curl -sf http://localhost:8000/health && echo '' || echo '后端未就绪'")
        run_remote(client, "curl -sf http://localhost:8000/api/v1/categories | head -c 500 && echo '' || echo 'API 未就绪'")
        run_remote(client, "curl -sI http://localhost/ | head -5")

        log("=" * 50)
        log("部署流程完成！")
        log("=" * 50)

    finally:
        client.close()
        log("SSH 连接已关闭。")


if __name__ == "__main__":
    main()
