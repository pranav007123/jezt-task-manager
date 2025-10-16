from transformers import pipeline

# Load a small, efficient model for testing
chatbot_pipeline = pipeline("text-generation", model="distilgpt2")

def get_huggingface_response(prompt):
    """
    Generate a response using a Hugging Face model.
    """
    result = chatbot_pipeline(prompt, max_length=100, num_return_sequences=1)
    response = result[0]["generated_text"]
    
    # Return only the new part of the response (trim repetition)
    return response[len(prompt):].strip()
