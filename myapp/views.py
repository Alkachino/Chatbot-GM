import os
import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from huggingface_hub import InferenceClient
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

            return JsonResponse({'response': text_response})
            
        except json.JSONDecodeError:
            return JsonResponse({'response': "Error: Formato de solicitud inválido."})
        except Exception as e:
            return JsonResponse({'response': f"Error: {str(e)}"})
    
    return JsonResponse({'error': 'Método no permitido'}, status=405)

def chat_view(request):
    return render(request, 'index.html')