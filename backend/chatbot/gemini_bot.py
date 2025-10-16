import google.generativeai as genai
from django.conf import settings
import os

def initialize_gemini():
    """Initialize the Gemini API by finding a supported model."""
    try:
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            print("❌ API key not found in settings")
            return None

        genai.configure(api_key=api_key)

        # Find a model that supports 'generateContent'
        model_name = None
        print("🔎 Searching for a supported generative model...")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"✅ Found supported model: {m.name}")
                model_name = m.name
                break
        
        if not model_name:
            print("❌ No model supporting 'generateContent' found for your API key.")
            print("Please check your Google Cloud project settings and ensure the Generative Language API is enabled.")
            return None

        # Initialize the found model
        model = genai.GenerativeModel(model_name)
        print(f"✅ Initialized model: {model_name}")
        return model

    except Exception as e:
        print(f"❌ Failed to initialize Gemini: {str(e)}")
        return None
        
        # Test the model with a simple prompt
        try:
            response = model.generate_content("Hello")
            print("Model test successful")
        except Exception as e:
            print(f"Model test failed: {e}")
            return None
            
        return model
        
    except Exception as e:
        print(f"Failed to initialize Gemini: {e}")
        return None

def get_gemini_response(prompt, model=None):
    """Get a response from the Gemini API."""
    try:
        if model is None:
            model = initialize_gemini()
        
        if model is None:
            return "⚠️ AI model not properly configured. Please check your API key."
        
        # Disable all safety filters for a less restrictive experience
        safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            },
        ]

        # Generate response
        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0.7,
                "max_output_tokens": 800,
            },
            safety_settings=safety_settings
        )

        # Check if the response was blocked and return a helpful message
        if not response.parts:
            print("❌ Response was blocked by safety filters.")
            return "I'm sorry, I cannot provide a response to that. Please try rephrasing your message."

        return response.text
            
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "⚠️ Gemini API error occurred. Please try again later."

def get_gemini_chat_response(message, history):
    """
    Get a conversational response from the Gemini API using a chat session.
    """
    try:
        model = initialize_gemini()
        if model is None:
            return "⚠️ AI model is not available."

        # Start a chat session with the existing history
        chat = model.start_chat(history=history)

        # Send the new message and get the response
        response = chat.send_message(message)

        if not response.parts:
            print("❌ Response was blocked by safety filters.")
            return "I'm sorry, I cannot provide a response to that. Please try rephrasing your message."

        return response.text

    except Exception as e:
        print(f"❌ Gemini Chat Error: {e}")
        return "⚠️ An error occurred while communicating with the Gemini API."