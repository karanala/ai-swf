"""Local-only tests. No connection to a public site."""
from unittest.mock import patch, MagicMock
from email.message import Message
import local

for url in ('http://example.org', 'https://127.0.0.1','https://10.0.0.1',
            'https://user@example.org','https://example.org/path?token=x',
            'https://example.org:8000','file:///etc/hosts'):
    try:
        local.import_url(url)
    except ValueError:
        continue
    raise AssertionError(url)

with patch.object(local.socket,'getaddrinfo',return_value=[(0,0,0,0,('93.184.216.34',443))]), \
     patch.object(local.http.client,'HTTPSConnection') as mock:
    conn=mock.return_value
    response=conn.getresponse.return_value
    response.status=200
    response.headers=Message()
    response.headers['Content-Type']='text/html'
    response.read.return_value=b'<head>ignore</head><p>Open gate</p><script>unsafe</script>'
    assert local.import_url('https://example.org/spec')['text']=='Open gate'
    conn.request.assert_called_once()
    response.status=302
    try: local.import_url('https://example.org/spec')
    except ValueError: pass
    else: raise AssertionError('Unexpected redirect')
print('Passed URL validation, redirect hold and HTML extraction')
