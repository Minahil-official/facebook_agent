from flask import Flask, render_template, request, jsonify
from agents import Runner
from main import agent
import asyncio

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_input = data.get('message')
    
    if not user_input:
        return jsonify({"error": "No message provided"}), 400

    try:
        # Fix for "There is no current event loop" in Flask thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Run the agent synchronously
        response = Runner.run_sync(agent, user_input)
        
        # Clean up
        loop.close()
        
        return jsonify({"response": response.final_output})
    except Exception as e:
        print(f"Error running agent: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
