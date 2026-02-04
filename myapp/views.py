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

            # Use RAG to get relevant context
            try:
                context, retrieved_docs = rag_service.get_relevant_context(user_message, k=8)
                print(f"Retrieved {len(retrieved_docs)} relevant chunks for query: {user_message}")
            except Exception as e:
                return JsonResponse({'response': f"Error al buscar información: {str(e)}"})


            
            # Generar respuesta con Ollama
            prompt = f"""Basándote SOLO en el siguiente contexto, responde la pregunta del usuario.

CONTEXTO:
{context}

PREGUNTA: {user_message}

Respuesta:"""
            
            # Preparar el payload para Ollama
            payload = {
                "model": settings.OLLAMA_MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "num_predict": 600
                }
            }
            
            # Realizar petición a Ollama
            try:
                response = requests.post(
                    settings.OLLAMA_API_URL,
                    json=payload,
                    timeout=30
                )
                response.raise_for_status()
                
                # Extraer la respuesta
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