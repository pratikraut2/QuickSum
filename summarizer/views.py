from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from PyPDF2 import PdfReader
import requests

from .utils import get_gemini_api_key

def get_available_models():
    """
    List available Gemini models for the API key
    """
    api_key = get_gemini_api_key()
    if not api_key:
        return []
    
    available_models = []
    for api_version in ['v1', 'v1beta']:
        try:
            url = f"https://generativelanguage.googleapis.com/{api_version}/models?key={api_key}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                models = response.json().get('models', [])
                for model in models:
                    name = model.get('name', '')
                    # Extract model name (remove 'models/' prefix if present)
                    if '/' in name:
                        name = name.split('/')[-1]
                    available_models.append((api_version, name))
        except:
            continue
    
    return available_models

# Use Gemini REST API directly for better compatibility
def generate_summary_with_gemini(prompt):
    """
    Use Gemini REST API to generate summary
    Tries multiple model names and API versions for compatibility
    """
    api_key = get_gemini_api_key()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in environment variables")
    
    # First, try to get available models
    available_models = get_available_models()
    
    # If we found available models, use those first
    if available_models:
        models_to_try = available_models
    else:
        # Fallback to common model names if listing fails
        models_to_try = [
            ("v1", "gemini-1.5-flash"),
            ("v1", "gemini-1.5-pro"),
            ("v1", "gemini-pro"),
            ("v1beta", "gemini-1.5-flash"),
            ("v1beta", "gemini-1.5-pro"),
            ("v1beta", "gemini-pro"),
        ]
    
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }]
    }
    
    last_error = None
    
    for api_version, model_name in models_to_try:
        try:
            url = f"https://generativelanguage.googleapis.com/{api_version}/models/{model_name}:generateContent?key={api_key}"
            
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                
                # Extract text from response
                if 'candidates' in result and len(result['candidates']) > 0:
                    if 'content' in result['candidates'][0] and 'parts' in result['candidates'][0]['content']:
                        if len(result['candidates'][0]['content']['parts']) > 0:
                            text = result['candidates'][0]['content']['parts'][0].get('text', '')
                            if text:
                                return text
                
                # If we got 200 but no text, try next model
                continue
            else:
                # Store error but try next model
                try:
                    error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
                    last_error = error_data.get('error', {}).get('message', f'HTTP {response.status_code}')
                except:
                    last_error = f'HTTP {response.status_code}: {response.text[:200]}'
                continue
                
        except Exception as e:
            last_error = str(e)
            continue
    
    # If all models failed, try to get available models for better error message
    available_info = ""
    try:
        available = get_available_models()
        if available:
            available_info = f" Available models: {', '.join([f'{v}/{m}' for v, m in available[:5]])}"
    except:
        pass
    
    raise Exception(f"All Gemini models failed. Last error: {last_error}.{available_info} Please check your API key at https://makersuite.google.com/app/apikey and ensure the Generative Language API is enabled.")

class CheckModelsAPIView(APIView):
    """
    Debug endpoint to check available models and API key status
    """
    def get(self, request):
        try:
            api_key = get_gemini_api_key()
            if not api_key:
                return Response({"error": "GEMINI_API_KEY is not set"}, status=status.HTTP_400_BAD_REQUEST)
            
            available_models = get_available_models()
            return Response({
                "api_key_set": True,
                "api_key_preview": api_key[:10] + "..." if len(api_key) > 10 else "***",
                "available_models": [f"{v}/{m}" for v, m in available_models],
                "total_models": len(available_models)
            })
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SummarizeTextAPIView(APIView):
    def post(self, request):
        text = request.data.get('text')
        if not text:
            return Response({"error": "No text provided."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            summary = generate_summary_with_gemini(f"Summarize this: {text}")
            return Response({"summary": summary})
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": f"Error generating summary: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SummarizePDFAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    def post(self, request):
        file = request.FILES.get('pdf')
        if not file:
            return Response({"error": "No PDF provided."}, status=status.HTTP_400_BAD_REQUEST)
        # Extract text from PDF
        reader = PdfReader(file)
        text = " ".join(page.extract_text() or '' for page in reader.pages)
        if not text.strip():
            return Response({"error": "PDF contains no readable text."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            # truncate to keep prompt small for free tier
            summary = generate_summary_with_gemini(f"Summarize this: {text[:3500]}")
            return Response({"summary": summary})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SummarizeReviewAPIView(APIView):
    def post(self, request):
        reviews = request.data.get('reviews')
        if not reviews:
            return Response({"error": "No reviews provided."}, status=status.HTTP_400_BAD_REQUEST)
        # Optionally join list of reviews to one string
        if isinstance(reviews, list):
            reviews = " ".join(reviews)
        try:
            summary = generate_summary_with_gemini(f"Summarize the following product reviews: {reviews}")
            return Response({"summary": summary})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
