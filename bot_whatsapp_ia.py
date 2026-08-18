import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import requests
from anthropic import Anthropic

load_dotenv()

app = Flask(__name__)
client = Anthropic()

PHONE_ID = os.getenv('WHATSAPP_PHONE_ID')
ACCESS_TOKEN = os.getenv('WHATSAPP_ACCESS_TOKEN')
VERIFY_TOKEN = os.getenv('WHATSAPP_VERIFY_TOKEN')
CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')

@app.route('/webhook', methods=['GET'])
def webhook_get():
      token = request.args.get('hub.verify_token')
      challenge = request.args.get('hub.challenge')
      if token == VERIFY_TOKEN:
                return challenge
            return 'Erro de verificação', 403

@app.route('/webhook', methods=['POST'])
def webhook_post():
      data = request.json
    if data['object'] == 'whatsapp_business_account':
              for entry in data.get('entry', []):
                            for change in entry.get('changes', []):
                                              if change['field'] == 'messages':
                                                                    msg_data = change['value'].get('messages', [])
                                                                    if msg_data:
                                                                                              msg = msg_data[0]
                                                                                              if msg['type'] == 'text':
                                                                                                                            user_msg = msg['text']['body']
                                                                                                                            phone = msg['from']
                                                                                                                            
                            response = client.messages.create(
                                                model='claude-opus-4-6',
                                                max_tokens=200,
                                                messages=[{
                                                    'role': 'user',
                                                    'content': f'Responda de forma breve e profissional: {user_msg}'
                                                }]
                            )

                                            bot_response = response.content[0].text
                                            send_whatsapp_msg(phone, bot_response)
                    return jsonify({'status': 'ok'}), 200

def send_whatsapp_msg(to_phone, message):
      url = f'https://graph.instagram.com/v18.0/{PHONE_ID}/messages'
    headers = {'Authorization': f'Bearer {ACCESS_TOKEN}'}
    payload = {
              'messaging_product': 'whatsapp',
              'to': to_phone,
              'type': 'text',
              'text': {'body': message}
    }
    requests.post(url, json=payload, headers=headers)

@app.route('/test', methods=['GET'])
def test():
      return jsonify({
                'claude_connected': bool(CLAUDE_API_KEY),
                'whatsapp_connected': bool(ACCESS_TOKEN),
                'status': 'Bot rodando!'
      })

if __name__ == '__main__':
      app.run(debug=False, host='0.0.0.0', port=int(os.getenv('PORT', 5000)))
