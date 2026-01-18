from flask import Flask, render_template, request, jsonify
import ollama
from agents import RouterAgent, ProductAgent, FitnessAgent

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize agents
router = RouterAgent()
product_agent = ProductAgent()
fitness_agent = FitnessAgent()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    print("🔄 App: Received chat request")
    message = request.form.get('message', '')
    mode = request.form.get('mode', 'scanner')
    file = request.files.get('file')

    # Determine intent
    if file:
        intent = 'SCAN'  # Force scan mode for images
        print("✅ App: Forced SCAN mode for uploaded image")
    else:
        intent = router.classify_intent(message)

    # Override with manual mode selection
    if mode == 'fitness':
        intent = 'CHAT'
        print("✅ App: Overridden to CHAT mode by user selection")
    elif mode == 'scanner':
        intent = 'SCAN'
        print("✅ App: Overridden to SCAN mode by user selection")

    response = ""

    if intent == 'SCAN':
        print("🔄 App: Routing to ProductAgent")
        if file:
            # Process image
            ingredients_text = product_agent.extract_text_from_image(file)
            response = product_agent.analyze_ingredients(ingredients_text)
        elif message.startswith('http'):
            # Process URL
            ingredients_text = product_agent.scrape_url(message)
            response = product_agent.analyze_ingredients(ingredients_text)
        else:
            response = "Please provide a URL or upload an image of the product ingredients for analysis."
    elif intent == 'CHAT':
        print("🔄 App: Routing to FitnessAgent")
        response = fitness_agent.chat(message)
    else:
        response = "I'm sorry, I can only help with ingredient analysis or fitness advice. Please try again."

    print("✅ App: Completed processing, sending response")
    return jsonify({'response': response})

if __name__ == '__main__':
    app.run(debug=True)
