import ollama
import requests
from bs4 import BeautifulSoup
import easyocr
import cv2
import tempfile
import os

class RouterAgent:
    def __init__(self):
        self.client = ollama.Client()

    def classify_intent(self, user_input):
        print("🔄 RouterAgent: Classifying user intent...")
        prompt = f"""
        Classify the user's input into one of these categories:
        - SCAN: If the input is about analyzing ingredients, products, food, cosmetics, or mentions URLs/images for safety analysis.
        - CHAT: If the input is about fitness, workout, diet, lifestyle advice, or general conversation.
        - OTHER: If it doesn't fit the above categories.

        User input: "{user_input}"

        Respond with only the category name: SCAN, CHAT, or OTHER.
        """
        response = self.client.generate(model='llama3.2', prompt=prompt)
        intent = response['response'].strip().upper()
        intent = intent if intent in ['SCAN', 'CHAT', 'OTHER'] else 'OTHER'
        print(f"✅ RouterAgent: Classified as {intent}")
        return intent

class ProductAgent:
    def __init__(self):
        self.client = ollama.Client()
        self.reader = easyocr.Reader(['en'])

    def scrape_url(self, url):
        try:
            print("🔄 ProductAgent: Scraping URL for ingredients...")
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
            soup = BeautifulSoup(response.content, 'html.parser')

            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.extract()

            # Look for ingredients in various ways
            ingredients = []

            # Method 1: Look for sections with ingredient-related headings
            headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'strong', 'b'])
            for heading in headings:
                if 'ingredient' in heading.get_text().lower():
                    # Get the next sibling elements
                    sibling = heading.find_next_sibling()
                    while sibling:
                        text = sibling.get_text().strip()
                        if text and len(text) > 10:  # Avoid very short texts
                            ingredients.append(text)
                        if sibling.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6'] or 'direction' in sibling.get_text().lower():
                            break
                        sibling = sibling.find_next_sibling()

            # Method 2: Look for lists that might contain ingredients
            lists = soup.find_all(['ul', 'ol'])
            for list_elem in lists:
                list_text = list_elem.get_text().strip()
                if len(list_text) > 50 and any(word in list_text.lower() for word in ['water', 'sugar', 'salt', 'oil', 'flour']):
                    ingredients.append(list_text)

            # Method 3: Look for divs or sections with ingredient-related classes/ids
            ingredient_sections = soup.find_all(['div', 'section'], class_=lambda x: x and 'ingredient' in x.lower())
            for section in ingredient_sections:
                text = section.get_text().strip()
                if text:
                    ingredients.append(text)

            # Method 4: Fallback to searching for ingredient keywords in paragraphs
            if not ingredients:
                paragraphs = soup.find_all('p')
                for p in paragraphs:
                    text = p.get_text().strip()
                    if 'ingredient' in text.lower() and len(text) > 20:
                        ingredients.append(text)

            # Clean and join ingredients
            if ingredients:
                # Remove duplicates and clean
                unique_ingredients = list(set(ingredients))
                result = ' '.join(unique_ingredients)
                print("✅ ProductAgent: Successfully scraped ingredients from URL")
                return result[:2000]  # Limit to 2000 chars
            else:
                # Fallback: return first 1000 chars of page text
                text = soup.get_text()[:1000]
                print("⚠️ ProductAgent: No specific ingredients found, using page text fallback")
                return text

        except Exception as e:
            print(f"❌ ProductAgent: Error scraping URL - {str(e)}")
            return f"Error scraping URL: {str(e)}"

    def extract_text_from_image(self, image_file):
        try:
            print("🔄 ProductAgent: Processing uploaded image...")
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
                image_file.save(temp_file.name)
                temp_path = temp_file.name

            # Read image and extract text
            image = cv2.imread(temp_path)
            results = self.reader.readtext(image)
            text = ' '.join([result[1] for result in results])

            # Clean up
            os.unlink(temp_path)
            print("✅ ProductAgent: Extracted text from image")
            return text
        except Exception as e:
            print(f"❌ ProductAgent: Error processing image - {str(e)}")
            return f"Error processing image: {str(e)}"

    def analyze_ingredients(self, ingredients_text):
        print("🔄 ProductAgent: Analyzing ingredients with LLM...")
        prompt = f"""
        You are a toxicologist and nutritionist. Analyze this ingredient list for food or cosmetic products.
        Flag harmful additives (e.g., high fructose corn syrup, parabens, artificial colors, preservatives).
        Provide a verdict: Safe or Unsafe.
        Explanation: Keep it in simple terms, under 200 words.

        Ingredients: {ingredients_text}

        Format your response as:
        Verdict: [Safe/Unsafe]
        Explanation: [Your analysis]
        """
        response = self.client.generate(model='llama3.2', prompt=prompt)
        result = response['response'].strip()
        print("✅ ProductAgent: Completed ingredient analysis")
        return result

class FitnessAgent:
    def __init__(self):
        self.client = ollama.Client()
        self.conversation_history = []

    def chat(self, user_message):
        print("🔄 FitnessAgent: Generating fitness advice...")
        self.conversation_history.append(f"User: {user_message}")

        # Keep only last 10 messages for context
        context = '\n'.join(self.conversation_history[-10:])

        prompt = f"""
        You are a professional fitness coach. Focus on lifestyle, diet, and workout improvements.
        Be motivating, encouraging, and provide practical advice.
        Respond conversationally based on the user's message and previous context.

        Conversation history:
        {context}

        Your response should be helpful and engaging.
        """
        response = self.client.generate(model='llama3.2', prompt=prompt)
        ai_response = response['response'].strip()
        self.conversation_history.append(f"Coach: {ai_response}")
        print("✅ FitnessAgent: Generated fitness response")
        return ai_response
