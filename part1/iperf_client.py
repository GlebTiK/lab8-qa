# Імпортуємо необхідний модуль, для виконання Linux команд із скрипта
import subprocess
import sys

import parser

# IP-адреса iperf3-сервера (PC2). Сервер у цій роботі піднімаємо вручну:
#   sudo ip netns exec pc2 iperf3 -s
server_ip = '10.99.0.2'
MIN_TRANSFER = 2    # MBytes за інтервал
MIN_BITRATE = 20    # Mbits/sec


def client(server_ip):
    """Підключається до iperf3-сервера і повертає (вивід, помилка)."""
    proc = subprocess.Popen(['iperf3', '-c', server_ip, '-t', '5'],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    output, error = proc.communicate()
    return output, error


if __name__ == '__main__':
    ip = sys.argv[1] if len(sys.argv) > 1 else server_ip
    result, error = client(ip)
    if error:
        print(error.strip())
        print('TEST FAILED: client error')
        sys.exit(1)

    result_list = parser.parser(result)
    # виводимо тільки ті інтервали, що відповідають умові
    for value in result_list:
        if value['Transfer'] > MIN_TRANSFER and value['Bitrate'] > MIN_BITRATE:
            print(value)

    bad = [v for v in result_list
           if v['Transfer'] <= MIN_TRANSFER or v['Bitrate'] <= MIN_BITRATE]
    if result_list and not bad:
        print(f'TEST PASSED: {len(result_list)} intervals, '
              f'Transfer > {MIN_TRANSFER} MBytes, Bitrate > {MIN_BITRATE} Mbits/sec')
    else:
        for v in bad:
            print('below limit:', v)
        print(f'TEST FAILED: {len(bad)} of {len(result_list)} intervals below limits')
        sys.exit(1)
