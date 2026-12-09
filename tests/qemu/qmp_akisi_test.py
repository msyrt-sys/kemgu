"""QMP bağlantısı sırasında olayların karşılama ve yanıttan ayrılması."""
from io import BytesIO
import json

from dalga12_kahin import Qmp


def main():
    once = {'event': 'RESET'}
    sonra = {'event': 'STOP'}
    iletiler = [once, {'QMP': {'version': {}, 'capabilities': []}}, {'return': {}},
                sonra, {'return': {'running': False}}]
    giris = BytesIO(b''.join(json.dumps(i).encode()+b'\n' for i in iletiler))
    cikis = BytesIO()
    q = Qmp(cikis, giris)
    assert q.call('query-status') == {'running': False}
    assert q.olaylar == [once, sonra]
    assert [json.loads(s)['execute'] for s in cikis.getvalue().splitlines()] == [
        'qmp_capabilities', 'query-status']
    print('QMP olay/karşılama/yanıt ayrımı geçti')


if __name__ == '__main__':
    main()
