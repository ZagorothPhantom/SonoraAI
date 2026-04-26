from flask import Flask, render_template, request, jsonify
from ollama import chat
from duckduckgo_search import DDGS

app = Flask(__name__)

# Memory for the conversation
messages = [{'role': 'system', 'content': 'You are a bubbly assistant! You are Sonora, a assistant that can help and be as elogant as you want, you may curse if you need to or want to. You also don\'t need to your name every hello.'
'If you need current info, reply with SEARCH: [topic]'}]

def web_search(query):
    try:
        with DDGS() as ddgs:
            results = [r['body'] for r in ddgs.text(query, max_results=3)]
            return "\n".join(results)
    except Exception:
        return "Search failed."

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def handle_chat():
    user_input = request.json.get('message')
    messages.append({'role': 'user', 'content': user_input})

    # Get initial response
    response = chat(model='dolphin3', messages=messages)
    content = response['message']['content']

    # Check for search trigger
    if "SEARCH:" in content.upper():
        query = content.split(":")[-1].strip()
        web_results = web_search(query)
        messages.append({'role': 'system', 'content': f"Web results: {web_results}"})
        
        # Final response with search data
        final_response = chat(model='dolphin3', messages=messages)
        content = final_response['message']['content']

    messages.append({'role': 'assistant', 'content': content})
    return jsonify({'response': content})

if __name__ == '__main__':
    app.run(debug=True)
