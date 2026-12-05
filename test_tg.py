import os
import urllib.request
import urllib.parse

token = open(os.path.expanduser('~/.tg_token')).read().strip()
chat_id = open(os.path.expanduser('~/.tg_chat_id')).read().strip()

text = '🤖 Тест связи! Блог готов к интеграции с Telegram.'
url = f'https://api.telegram.org/bot{token}/sendMessage'
data = urllib.parse.urlencode({'chat_id': chat_id, 'text': text}).encode('utf-8')
req = urllib.request.Request(url, data=data)

try:
    response = urllib.request.urlopen(req)
    print('✅ Сообщение успешно отправлено! Проверьте Telegram.')
except Exception as e:
    print(f'❌ Ошибка: {e}')
