import os
import json
import requests
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from dotenv import load_dotenv
from .utils.rag_service import RAGService

load_dotenv()

# Initialize RAG service
rag_service = None
try:
    rag_service = RAGService()
    rag_service.initialize_vector_store()
    print("RAG service initialized successfully")
except Exception as e:
    print(f"Error initializing RAG service: {str(e)}")



@csrf_exempt
def get_bot_response(request):
    global rag_service
    
    if request.method == 'POST':
        try:
            # Initialize RAG service if not already done
            if rag_service is None:
                try:
                    rag_service = RAGService()
                    rag_service.initialize_vector_store()
                except Exception as e:
                    return JsonResponse({
                        'response': "Error: No puedo acceder a los documentos. Por favor verifica que los archivos PDF estén correctamente ubicados."
                    })
            


            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            
            if not user_message:
                return JsonResponse({'response': "Por favor ingresa una pregunta."})

            # Use RAG to get relevant context with similarity scores
            try:
                context, docs_with_scores = rag_service.get_relevant_context_with_scores(user_message, k=8)
                print(f"Retrieved {len(docs_with_scores)} relevant chunks for query: {user_message}")
                
                # Log similarity scores for debugging
                for i, (doc, score) in enumerate(docs_with_scores):
                    print(f"  Chunk {i+1} - Similarity score: {score:.4f}")
                
            except Exception as e:
                return JsonResponse({'response': f"Error al buscar información: {str(e)}"})

            # Check if any documents are relevant enough
            # FAISS uses L2 distance: lower scores = higher similarity
            if not docs_with_scores or all(score > settings.SIMILARITY_THRESHOLD for doc, score in docs_with_scores):
                return JsonResponse({
                    'response': "No encuentro información relevante sobre tu pregunta en los documentos disponibles. Por favor, reformula tu pregunta o consulta sobre temas relacionados con las prácticas y procedimientos de GM que están en la documentación."
                })

            
            # Generate response with Ollama using strict prompt
            system_message = """Eres un asistente que responde EXCLUSIVAMENTE basándote en la documentación de General Motors proporcionada.

REGLAS ESTRICTAS:
1. SOLO responde con información que esté explícitamente en el CONTEXTO proporcionado
2. NO uses tu conocimiento general o información externa
3. Si el CONTEXTO no contiene información suficiente para responder, di claramente: "No encuentro información sobre esto en los documentos disponibles."
4. NO inventes, supongas o extrapoles información
5. Cita o parafrasea directamente del CONTEXTO cuando respondas
6. Sé conciso y directo en tus respuestas"""

            user_prompt = f"""CONTEXTO DE DOCUMENTOS:
{context}

PREGUNTA DEL USUARIO:
{user_message}

Responde basándote ÚNICAMENTE en el CONTEXTO anterior. Si no hay información relevante, indícalo claramente."""
            
            # Prepare payload for Ollama
            payload = {
                "model": settings.OLLAMA_MODEL,
                "messages": [
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_prompt}
                ],
                "stream": False,
                "options": {
                    "temperature": 0.1,  # More deterministic, less creative
                    "top_p": 0.9,
                    "num_predict": 400   # More concise responses
                }
            }
            
            # Make request to Ollama
            try:
                response = requests.post(
                    settings.OLLAMA_API_URL,
                    json=payload,
                    timeout=30
                )
                response.raise_for_status()
                
                # Extract response
                ollama_response = response.json()
                text_response = ollama_response['message']['content']
                
            except requests.exceptions.ConnectionError:
                return JsonResponse({
                    'response': "Error: No se puede conectar con Ollama. Por favor verifica que Ollama esté corriendo en tu máquina."
                })
            except requests.exceptions.Timeout:
                return JsonResponse({
                    'response': "Error: La solicitud a Ollama tardó demasiado tiempo. Intenta de nuevo."
                })
            except requests.exceptions.RequestException as e:
                return JsonResponse({
                    'response': f"Error al comunicarse con Ollama: {str(e)}"
                })

            return JsonResponse({'response': text_response})
            
        except json.JSONDecodeError:
            return JsonResponse({'response': "Error: Formato de solicitud inválido."})
        except Exception as e:
            return JsonResponse({'response': f"Error: {str(e)}"})
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)

def chat_view(request):
    return render(request, 'index.html')