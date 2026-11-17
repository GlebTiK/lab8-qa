import subprocess
import time

import paramiko
import pytest

# Дані сервера (PC2) для підключення по ssh і підняття iperf3-сервера
server_ip = '10.99.0.2'
username = 'ubuntu'
key_file = '/home/ubuntu/.ssh/id_lab8'   # вхід за ключем: паролі на сервері вимкнено


def pytest_addoption(parser):
    parser.addoption('--min-transfer', type=float, default=2, help='MBytes')
    parser.addoption('--min-bitrate', type=float, default=20, help='Mbits/sec')


@pytest.fixture
def limits(request):
    return request.config.getoption('--min-transfer'), request.config.getoption('--min-bitrate')


@pytest.fixture(scope='function')
def server():
    """Підключається до сервера по ssh (paramiko), піднімає iperf3-сервер,
    після тесту зупиняє його і закриває ssh-з'єднання.
    :return: повідомлення про помилку від сервера, якщо таке є
    """
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(server_ip, username=username, key_filename=key_file)
    # -s: режим сервера, -1: обслужити одного клієнта, -D: працювати у фоні
    _, stdout, stderr = ssh.exec_command('iperf3 -s -1 -D')
    stdout.channel.recv_exit_status()
    error = stderr.read().decode()
    time.sleep(0.5)
    yield error
    # teardown: виконується після тесту незалежно від результату
    ssh.exec_command('pkill -x iperf3')
    ssh.close()


@pytest.fixture(scope='function')
def client(server):
    """Запускає iperf3-клієнт через subprocess і повертає (вивід, помилка)."""
    proc = subprocess.Popen(['iperf3', '-c', server_ip, '-t', '5'],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    output, error = proc.communicate()
    return output, server + error
