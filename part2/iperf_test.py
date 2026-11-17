# Імпортуємо модуль, у якому написаний парсер
import parser


class TestSuite():

    def test_iperf3_client_connection(self, client, limits):
        """Перевіряє пропускну здатність: у кожному інтервалі iperf3
        Transfer > min_transfer (MBytes) і Bitrate > min_bitrate (Mbits/sec).
        Перед цим перевіряє, що клієнт не повернув помилку (stderr порожній).
        """
        result, error = client
        min_transfer, min_bitrate = limits
        assert not error, f'iperf3 error: {error.strip()}'

        intervals = parser.parser(result)
        assert intervals, 'iperf3 output has no intervals'
        for value in intervals:
            assert value['Transfer'] > min_transfer, value
            assert value['Bitrate'] > min_bitrate, value
