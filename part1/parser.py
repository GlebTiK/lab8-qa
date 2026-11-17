# Парсер виводу iperf3-клієнта
import re

# Рядок інтервалу клієнта iperf3 (TCP), наприклад:
# [  5]   1.00-2.00   sec  2.25 MBytes  18.9 Mbits/sec    0   3.15 MBytes
REGEXP = re.compile(
    r'\[\s*\d+\]\s+(?P<Interval>[\d.]+-[\d.]+)\s+sec\s+'
    r'(?P<Transfer>[\d.]+)\s+(?P<Tu>[KMG]?)Bytes\s+'
    r'(?P<Bitrate>[\d.]+)\s+(?P<Bu>[KMG]?)bits/sec\s+'
    r'(?P<Retr>\d+)\s+(?P<Cwnd>[\d.]+)\s+(?P<Cu>[KMG]?)Bytes'
)
KEYS = ('Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd')

# iperf3 сам обирає одиниці (896 KBytes, 2.25 MBytes), тому приводимо до:
# Transfer - MBytes, Bitrate - Mbits/sec, Cwnd - KBytes
BYTES_TO_MB = {'': 1 / 1024 ** 2, 'K': 1 / 1024, 'M': 1, 'G': 1024}
BITS_TO_MBIT = {'': 1e-6, 'K': 1e-3, 'M': 1, 'G': 1e3}
BYTES_TO_KB = {'': 1 / 1024, 'K': 1, 'M': 1024, 'G': 1024 ** 2}


def parser(output):
    """Повертає список усіх інтервалів iperf3, наприклад:
    {'Interval': '1.00-2.00', 'Transfer': 3.91, 'Bitrate': 32.8, 'Retr': 0.0, 'Cwnd': 320.0}
    Підсумкові рядки sender/receiver не мають Cwnd і тому не потрапляють у список.
    """
    result = []
    for m in REGEXP.finditer(output):
        result.append({
            'Interval': m['Interval'],
            'Transfer': round(float(m['Transfer']) * BYTES_TO_MB[m['Tu']], 3),
            'Bitrate': round(float(m['Bitrate']) * BITS_TO_MBIT[m['Bu']], 2),
            'Retr': float(m['Retr']),
            'Cwnd': round(float(m['Cwnd']) * BYTES_TO_KB[m['Cu']], 1),
        })
    return result
