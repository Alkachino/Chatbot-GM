import os
import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.templatetags.static import static
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
from .utils.rag_service import RAGService
from .utils.image_analysis_service import ImageAnalysisService

load_dotenv()

# Initialize RAG service
rag_service = None
try:
    rag_service = RAGService()
    rag_service.initialize_vector_store()
    print("RAG service initialized successfully")
except Exception as e:
    print(f"Error initializing RAG service: {str(e)}")

# Initialize Image Analysis service
image_service = None
try:
    image_service = ImageAnalysisService()
    image_service.analyze_all_images()
    print("Image analysis service initialized successfully")
except Exception as e:
    print(f"Error initializing image analysis service: {str(e)}")

@csrf_exempt
def get_bot_response(request):
    global rag_service, image_service
    
    if request.method == 'POST':
        try:
            # Verificar configuración
            hf_token = os.getenv('HF_API_TOKEN')
            if not hf_token:
                return JsonResponse({'response': "Error: Token de API no configurado"})

            # Initialize RAG service if not already done
            if rag_service is None:
                try:
                    rag_service = RAGService()
                    rag_service.initialize_vector_store()
                except Exception as e:
                    return JsonResponse({
                        'response': "Error: No puedo acceder a los documentos. Por favor verifica que los archivos PDF estén correctamente ubicados."
                    })
            
            # Initialize Image Analysis service if not already done
            if image_service is None:
                try:
                    image_service = ImageAnalysisService()
                    image_service.analyze_all_images()
                except Exception as e:
                    print(f"Warning: Image analysis service not available: {str(e)}")

            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            
            if not user_message:
                return JsonResponse({'response': "Por favor ingresa una pregunta."})

            # Use RAG to get relevant context
            try:
                context, retrieved_docs = rag_service.get_relevant_context(user_message, k=3)
                print(f"Retrieved {len(retrieved_docs)} relevant chunks for query: {user_message}")
            except Exception as e:
                return JsonResponse({'response': f"Error al buscar información: {str(e)}"})

            # Get relevant images using image analysis service
            relevant_images = []
            if image_service:
                try:
                    relevant_images = image_service.get_relevant_images(user_message, k=3)
                    print(f"Found {len(relevant_images)} relevant images for query")
                except Exception as e:
                    print(f"Error getting relevant images: {str(e)}")
            
            # Generar respuesta con el modelo
            client = InferenceClient(provider="nebius", api_key=hf_token)
            
            # Simplified prompt - no need to ask LLM to select images
            prompt = f"""Basándote SOLO en el siguiente contexto, responde la pregunta del usuario.

CONTEXTO:
{context}

PREGUNTA: {user_message}

Respuesta:"""
            
            response = client.chat.completions.create(
                model="deepseek-ai/DeepSeek-V3-0324",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=600,
                temperature=0.3,
                top_p=0.9
            )
            
            text_response = response.choices[0].message.content
            
            # Build images with metadata from image analysis service
            images_with_metadata = []
            for img in relevant_images:
                images_with_metadata.append({
                    "url": static(f"images/BP/{img['filename']}"),
                    "title": img['title'],
                    "description": img['description']
                })

            return JsonResponse({'text_response': text_response, 'images': images_with_metadata})
            
        except json.JSONDecodeError:
            return JsonResponse({'response': "Error: Formato de solicitud inválido."})
        except Exception as e:
            return JsonResponse({'response': f"Error: {str(e)}"})
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)

def chat_view(request):
    return render(request, 'index.html')