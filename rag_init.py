import os, yaml, sys, shutil, subprocess

MASTER_VENV = "/home/vboxuser/labs/rag_builder/.venv_master"
TEMPLATES_DIR = "/home/vboxuser/labs/rag_builder/templates"
ROOT_DIR = "/home/vboxuser/labs/rag_builder"

def check_env_health():
    """Verifica si el entorno maestro tiene las librerías críticas instaladas."""
    if not os.path.exists(MASTER_VENV): return False
    python_exe = os.path.join(MASTER_VENV, "bin", "python")
    try:
        # Intentamos importar una de las librerías que falló (dotenv)
        subprocess.run([python_exe, "-c", "import dotenv, langchain, fpdf"], 
                       check=True, capture_output=True)
        return True
    except:
        return False

def ensure_master_env():
    """Garantiza que el entorno maestro sea funcional."""
    print("\n📦 [1/4] Verificando Salud del Entorno Maestro...")
    
    health_ok = check_env_health()

    if not health_ok:
        print("⚠️  Entorno no encontrado o corrupto (faltan librerías). Reinstalando...")
        if os.path.exists(MASTER_VENV): shutil.rmtree(MASTER_VENV)
        
        try:
            subprocess.run([sys.executable, "-m", "venv", MASTER_VENV], check=True)
            print("📥 Instalando dependencias (esto tardará 2-3 min solo esta vez)...")
            pip_path = os.path.join(MASTER_VENV, "bin", "pip")
            subprocess.run([pip_path, "install", "--upgrade", "pip"], check=True)
            subprocess.run([pip_path, "install", "-r", os.path.join(ROOT_DIR, "requirements.txt")], check=True)
            print("✅ Entorno Maestro restaurado correctamente.")
        except subprocess.CalledProcessError as e:
            print(f"❌ FALLO CRÍTICO: No se pudo preparar el entorno: {e}")
            sys.exit(1)
    else:
        print("✅ Entorno Maestro saludable.")

# generar_demo_pdf eliminada para permitir el uso de documentos propios

def inyectar_plantillas(project_path, project_name):
    """Copia la lógica real de /templates al nuevo proyecto."""
    print(f"🏗️  [2/4] Inyectando arquitectura real desde /templates...")
    mapping = {
        "ingestion_tpl.py": "ingestion/pipeline.py",
        "retrieval_tpl.py": "retrieval/engine.py",
        "generation_tpl.py": "engine/generation.py"
    }
    for src, dst in mapping.items():
        src_path = os.path.join(TEMPLATES_DIR, src)
        dst_path = os.path.join(project_path, dst)
        if os.path.exists(src_path):
            os.makedirs(os.path.dirname(dst_path), exist_ok=True)
            shutil.copy(src_path, dst_path)
    
    # Crear un main.py ORQUESTADOR real
    main_content = f"""import os
from dotenv import load_dotenv
from ingestion.pipeline import IngestionPipeline
from retrieval.engine import RetrievalEngine
from engine.generation import GenerationEngine
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_community.vectorstores import Chroma

def start_rag():
    load_dotenv()
    print("\\n🚀 SISTEMA RAG ACTIVO: {project_name}")
    
    raw_dir = "data/raw/"
    pdfs = [f for f in os.listdir(raw_dir) if f.endswith(".pdf")]
    
    if pdfs:
        # Ingestar todos los PDFs encontrados
        pipeline = IngestionPipeline()
        all_chunks = []
        for pdf in pdfs:
            print(f"📥 Paso 1: Ingesta de {{pdf}}...")
            all_chunks.extend(pipeline.procesar_archivo(os.path.join(raw_dir, pdf)))
        
        print(f"💾 Paso 2: Creación de BD Vectorial semántica ({{len(all_chunks)}} fragmentos)...")
        embeddings = OllamaEmbeddings(model="nomic-embed-text") 
        # Forzamos recreación de la BD para evitar duplicados en cada reinicio
        if os.path.exists("data/vector_db"):
            import shutil
            shutil.rmtree("data/vector_db")
        
        vector_db = Chroma.from_documents(all_chunks, embeddings, persist_directory="data/vector_db")
        
        print("⚙️ Paso 3: Motores de Recuperación Híbrida...")
        retrieval = RetrievalEngine(vector_db)
        retrieval.configurar_busqueda_hibrida(all_chunks)
        
        print("🤖 Paso 4: Generación con LLM (Ollama - Llama 3.2 3B / Gemma 2B)...")
        # Sugerimos llama3.2 (3B) o gemma2:2b para mayor estabilidad que 1B
        llm = ChatOllama(model="llama3.2:latest", temperature=0) 
        gen_engine = GenerationEngine(llm)
        gen_engine.configurar_cadena(retrieval.hybrid_retriever)
        
        print("\\n✅ SISTEMA LISTO. Escribe 'salir' para terminar.")
        while True:
            query = input("❓ Hazme una pregunta sobre el PDF: ")
            if query.lower() in ['salir', 'exit', 'q']: break
            if not query.strip(): continue
            print("\\n💡 RESPUESTA:")
            for chunk in gen_engine.generar_respuesta_stream(query):
                print(chunk, end="", flush=True)
            print("\\n")
    else:
        print("❌ ERROR: No se encontraron archivos PDF en data/raw/")

if __name__ == "__main__":
    start_rag()
"""
    with open(os.path.join(project_path, "main.py"), "w") as f:
        f.write(main_content)

def inicializar_arquitecto():
    print("\n" + "🏛️  RAG-ARCHITECT V4.2: AUTOMACIÓN TOTAL ".center(60, "="))
    
    nombre = input("\n🔹 Nombre del Nuevo Proyecto: ").strip()
    if not nombre: return
    
    project_path = os.path.join(os.getcwd(), nombre)
    if os.path.exists(project_path):
        confirm = input(f"⚠️  El proyecto '{nombre}' ya existe. ¿Sobrescribir? (s/n): ").lower()
        if confirm != 's': return
        shutil.rmtree(project_path)
    
    os.makedirs(project_path)
    
    # 1. Asegurar entorno (esta vez con chequeo real)
    ensure_master_env()
    
    # 2. Estructura básica
    for d in ["ingestion", "retrieval", "engine", "data/raw", "data/vector_db", "core"]:
        os.makedirs(os.path.join(project_path, d), exist_ok=True)
        with open(os.path.join(project_path, d, "__init__.py"), "w") as f: pass

    # 3. Inyección y Datos (PDF omitido por petición del usuario)
    inyectar_plantillas(project_path, nombre)

    # Inyectar ARCHIVOS MAESTROS si existen en /master_data
    master_data_dir = os.path.join(ROOT_DIR, "master_data")
    if os.path.exists(master_data_dir):
        for f_name in os.listdir(master_data_dir):
            if f_name.endswith(".pdf"):
                shutil.copy(os.path.join(master_data_dir, f_name), 
                            os.path.join(project_path, "data/raw/", f_name))
                print(f"📦 Archivo maestro inyectado: {f_name}")
    
    # .env y Lanzador robusto con ruta absoluta al Python del maestro
    # Hemos incluido la API Key maestra que proporcionaste para Gemini
    with open(os.path.join(project_path, ".env"), "w") as f:
        f.write("GOOGLE_API_KEY=AIzaSyAMVSrxRr6ZLfhLYWk5NINfY1DVKG5jwqo\n")
        f.write("OPENAI_API_KEY=\n# OLLAMA CONFIG\nOLLAMA_HOST=http://localhost:11434\n")
    
    master_python = os.path.join(MASTER_VENV, "bin", "python")
    run_sh = os.path.join(project_path, "run.sh")
    with open(run_sh, "w") as f:
        f.write("#!/bin/bash\n")
        f.write(f"export PYTHONPATH=$PYTHONPATH:{os.getcwd()}/{nombre}\n")
        f.write(f"{master_python} main.py\n")
    os.chmod(run_sh, 0o755)

    print(f"\n✨ [4/4] Proyecto '{nombre}' CONFIGURADO AL 99%.")
    print(f"👉 Inicia con: ./run.sh")
    
    lanzar = input("\n🚀 ¿Lanzar Ingesta y Chat ahora? (s/n) [n]: ").lower()
    if lanzar == 's':
        os.chdir(project_path)
        subprocess.run(["./run.sh"])

if __name__ == "__main__":
    inicializar_arquitecto()