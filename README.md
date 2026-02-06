# Chatbot-GM 🤖


## 📸 Interfaz del Chatbot

![Interfaz del GM Best Practices Assistant](static/images/screenshots/chatbot_interface.png)

_GM Best Practices Assistant - Interfaz principal mostrando las áreas de prácticas disponibles y el asistente conversacional powered by DeepSeek-R1 (Modelo Local)_

## 📖 Descripción

Un chatbot inteligente basado en Django que utiliza **Retrieval-Augmented Generation (RAG)** para responder preguntas **exclusivamente** sobre documentación de General Motors. El sistema combina búsqueda semántica con modelos de lenguaje locales (Ollama) para proporcionar respuestas precisas basadas únicamente en los documentos cargados, sin usar conocimiento general del modelo.

## 🌟 Características Principales

- **RAG (Retrieval-Augmented Generation)**: Sistema de búsqueda semántica usando FAISS y LangChain
- **Embeddings Eficientes**: Utiliza `sentence-transformers/all-MiniLM-L6-v2` para generar embeddings de alta calidad
- **Modelo de Lenguaje Local**: Integración con DeepSeek-R1:8b a través de Ollama (100% local, privado)
- **Restricción de Respuestas**: Solo responde con información contenida en los documentos PDF cargados
- **Verificación de Relevancia**: Sistema de similarity scores para rechazar preguntas fuera del dominio
- **Soporte Multiidioma**: Procesa documentos en español e inglés
- **Interfaz Web Moderna**: UI intuitiva construida con Django con tema claro/oscuro
- **Procesamiento de PDFs**: Carga y procesa documentos PDF automáticamente
- **Caché de Vectores**: Almacenamiento persistente del índice FAISS para respuestas rápidas

## 🏗️ Arquitectura

```
Chatbot-GM/
├── myapp/                      # Aplicación principal Django
│   ├── data/                   # Documentos PDF y índice FAISS
│   │   ├── *.pdf              # Documentos fuente
│   │   └── faiss_index/       # Índice vectorial persistente
│   ├── utils/                  # Utilidades
│   │   └── rag_service.py     # Servicio RAG principal
│   ├── static/                 # Archivos estáticos
│   │   └── images/BP/         # Imágenes de referencia
│   ├── views.py               # Lógica de vistas
│   └── models.py              # Modelos de datos
├── mysite/                     # Configuración Django
├── templates/                  # Plantillas HTML
├── requirements.txt           # Dependencias Python
├── manage.py                  # Script de gestión Django
└── .env                       # Variables de entorno
```

## 🚀 Instalación

### Prerrequisitos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git
- **Ollama** instalado ([Descargar aquí](https://ollama.com/download))

### Pasos de Instalación

1. **Clonar el repositorio**

   ```bash
   git clone https://github.com/Alkachino/Chatbot-GM.git
   cd Chatbot-GM
   ```

2. **Crear y activar entorno virtual**

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instalar dependencias**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**

   Crea un archivo `.env` en la raíz del proyecto con el siguiente contenido:

   ```env
   # Django Configuration
   DJANGO_SECRET_KEY=tu_clave_secreta_django
   DEBUG=True
   ALLOWED_HOSTS=*

   # Ollama Configuration (Modelo Local)
   OLLAMA_API_URL=http://localhost:11434/api/chat
   OLLAMA_MODEL=deepseek-r1:8b

   # RAG Configuration
   SIMILARITY_THRESHOLD=1.8
   ```

   > **Nota**: Genera una SECRET_KEY con: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`

5. **Instalar Ollama y descargar el modelo**

   ```bash
   # Descarga Ollama desde https://ollama.com/download e instálalo
   
   # Descargar el modelo DeepSeek-R1:8b (~4.7 GB)
   ollama pull deepseek-r1:8b
   
   # Verificar que funciona
   ollama run deepseek-r1:8b "Hello"
   ```

6. **Preparar documentos**

   Coloca tus archivos PDF en el directorio `myapp/data/`:

   ```bash
   # Los PDFs deben estar en formato .pdf
   myapp/data/tu_documento.pdf
   ```

7. **Inicializar la base de datos**

   ```bash
   python manage.py migrate
   ```

8. **Inicializar el índice RAG**

   El índice FAISS se creará automáticamente la primera vez que ejecutes el servidor. Esto puede tardar unos minutos dependiendo del tamaño de tus documentos.

## 💻 Uso

### Ejecutar el Servidor de Desarrollo

```bash
python manage.py runserver
```

El servidor estará disponible en `http://127.0.0.1:8000/`

### Interactuar con el Chatbot

1. Abre tu navegador y ve a `http://127.0.0.1:8000/`
2. Escribe tu pregunta en el campo de texto
3. El chatbot buscará información relevante en los documentos PDF
4. Recibirás una respuesta con texto e imágenes relacionadas (si aplica)

### Reconstruir el Índice FAISS

Si actualizas los documentos PDF, puedes forzar la reconstrucción del índice:

```python
# En myapp/views.py, modifica la inicialización:
rag_service.initialize_vector_store(force_rebuild=True)
```

## 🔧 Configuración Avanzada

### Parámetros del RAG Service

Puedes ajustar los parámetros del servicio RAG en `myapp/views.py`:

```python
rag_service = RAGService(
    data_dir='myapp/data',      # Directorio de documentos
    chunk_size=1000,             # Tamaño de chunks de texto
    chunk_overlap=200            # Superposición entre chunks
)
```

### Ajustar el Número de Documentos Recuperados

En `myapp/views.py`, línea 50:

```python
context, docs_with_scores = rag_service.get_relevant_context_with_scores(user_message, k=8)
# k = número de chunks relevantes a recuperar
```

### Configurar el Modelo de Lenguaje

Modifica los parámetros del modelo en `myapp/views.py` o cambia de modelo:

```python
# En .env, cambiar modelo
OLLAMA_MODEL=llama3.2:3b  # Modelo más ligero

# En views.py, ajustar parámetros
"options": {
    "temperature": 0.1,      # 0.0-1.0 (más bajo = más determinista)
    "top_p": 0.9,            # Nucleus sampling
    "num_predict": 400       # Longitud máxima de respuesta
}
```

### Ajustar el Umbral de Similitud

En `.env`, modifica el umbral para controlar qué tan estricto es el filtro:

```env
SIMILARITY_THRESHOLD=1.8  # Valores menores = más estricto, mayores = más permisivo
```

> **Nota**: FAISS usa distancia L2 donde valores **más bajos = mayor similitud**. Ajusta según tus necesidades.

## 📚 Tecnologías Utilizadas

### Backend

- **Django 5.2**: Framework web
- **LangChain**: Framework para aplicaciones LLM
- **FAISS**: Búsqueda de similitud vectorial
- **HuggingFace Transformers**: Modelos de embeddings
- **Sentence Transformers**: Generación de embeddings semánticos

### Procesamiento de Documentos

- **PyPDF**: Extracción de texto de PDFs
- **RecursiveCharacterTextSplitter**: División inteligente de texto

### Modelo de IA

- **DeepSeek-R1:8b** (Ollama): Modelo de lenguaje local para generación de respuestas
- **Ollama**: Plataforma para ejecutar modelos de lenguaje localmente
- **all-MiniLM-L6-v2**: Modelo de embeddings ligero y eficiente (384 dimensiones)

## 🔍 Cómo Funciona el RAG

1. **Indexación** (Primera ejecución):

   - Los PDFs se cargan desde `myapp/data/`
   - El texto se divide en chunks de 1000 caracteres con 200 de superposición
   - Cada chunk se convierte en un vector usando embeddings
   - Los vectores se almacenan en un índice FAISS

2. **Consulta** (Cada pregunta):
   - La pregunta del usuario se convierte en un vector
   - FAISS busca los 3 chunks más similares
   - Los chunks relevantes se envían como contexto al LLM
   - El LLM genera una respuesta basada en el contexto
   - Se incluyen imágenes relevantes si están disponibles

## 🐛 Solución de Problemas

### Error: "No PDF files found"

- Verifica que los archivos PDF estén en `myapp/data/`
- Asegúrate de que tengan la extensión `.pdf`

### Error: "Token de API no configurado"

- Verifica que el archivo `.env` existe
- Confirma que `HF_API_TOKEN` está correctamente configurado

### El índice FAISS no se carga

- Elimina la carpeta `myapp/data/faiss_index/`
- Reinicia el servidor para reconstruir el índice

### Respuestas lentas

- Reduce el valor de `k` en `get_relevant_context()`
- Considera usar un modelo de embeddings más pequeño
- Reduce `max_tokens` en la configuración del LLM

## 🤝 Contribuir

Las contribuciones son bienvenidas. Por favor:

1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto es de uso interno para General Motors.

## 👥 Autor

- **Alkachino** - [GitHub](https://github.com/Alkachino)

## 🙏 Agradecimientos

- HuggingFace por la infraestructura de modelos
- LangChain por el framework RAG
- Facebook AI Research por FAISS
- La comunidad de Django

---

**Nota**: Este proyecto está en desarrollo activo. Las características y la documentación pueden cambiar.
