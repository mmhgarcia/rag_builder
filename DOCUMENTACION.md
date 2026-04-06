# Documentación Técnica: RAG Builder Local

Este documento describe la arquitectura, componentes y flujo de ejecución del **RAG Builder**, una estructura automatizada encargada de inicializar, orquestar y generar sistemas Retrieval-Augmented Generation (RAG) para funcionar localmente. Está diseñado utilizando un enfoque de plantillas que inyectan funcionalidades RAG base con **LangChain**, **Ollama** y bases de datos vectoriales locales (**Chroma**).

## 1. Arquitectura del Proyecto (RAG Builder)

El proyecto matriz sigue un diseño de "scaffolding" para crear un ambiente completo y aislado por cada versión:

```text
rag_builder/
├── rag_init.py                 # Script generador y orquestador maestro (RAG-ARCHITECT).
├── master_config.yaml          # Configuraciones y parámetros globales.
├── .env                        # Variables de entorno maestras.
├── requirements.txt            # Dependencias del proyecto.
├── core/                       # Lógica principal del generador base.
├── engine/                     # Motores lógicos transversales del sistema base.
├── infrastructure/             # Lógica e integración con infraestructuras externas.
├── ingestion/                  # Lógica para indexación a lo largo del framework.
├── master_data/                # Almacén de archivos PDF maestros para inyectar a proyectos creados (ej. "Técnicas...").
├── monitoring/                 # Herramientas para la telemetría y observabilidad.
├── templates/                  # Plantillas inyectadas al crear nuevos proyectos RAG:
│   ├── ingestion_tpl.py        # Plantilla de pipeline.py (Limpieza, chunking).
│   ├── retrieval_tpl.py        # Plantilla de engine.py (Búsqueda híbrida).
│   ├── generation_tpl.py       # Plantilla de generation.py (Generador LLM).
│   ├── evaluation_tpl.py       # Plantilla de evaluación de calidad del modelo.
│   └── docker_tpl.yaml         # Configuración base de empaquetado Docker.
├── tests/                      # Banco de de pruebas automatizadas del proyecto base.
└── [Proyectos Generados]/      # Directorios creados interactivamente (Ej: version_caramelo16/).
    ├── main.py                 # Orquestador del sistema RAG específico y ejecutable.
    ├── run.sh                  # Lanzador shell de entorno RAG.
    ├── data/raw/               # Destino donde se inyectan los PDF's maestros.
    ├── data/vector_db/         # Base de datos vectorial persistida (Chroma).
    └── ingestion/, retrieval/, engine/ # Códigos inyectados a partir de las plantillas.
```

## 2. Flujo de Ejecución del Scaffolding (`rag_init.py`)

El funcionamiento del script orquestador base se divide en cuatro grandes fases:

1. **Verificación de Entorno**: Crea, valida o purga un entorno virtual (`.venv_master`) para asegurar la existencia de librerías críticas en base al `requirements.txt`.
2. **Generación Específica del Proyecto**: Inicializa internamente las rutas modulares (`ingestion/`, `retrieval/`, `engine/`, `data/`).
3. **Inyección de Dependencias**:
    * **Plantillas:** Vuelca la lógica base desde la carpeta `templates/` a los módulos en código funcional .py en la carpeta de destino. 
    * **Master Data:** Copia todos los documentos fuentes de `.pdf` desde `master_data/` directamente a `[nuevo_proyecto]/data/raw/` para mantener consistencia de prueba en prueba.
    * **Punto de Entrada:** Se crea el archivo ejecutable `main.py` de forma autogenerada.
4. **Bootstrapping Interactivo**: Opcionalmente, lanza la compilación del orquestador llamando a `./run.sh` al momento de ser culminado, empezando de forma autónoma el proceso de carga del LLM, chunking, y habilitando una shell iterativa RAG.

---

## 3. Tecnologías de los Sistemas RAG Generados

Los proyectos derivados utilizarán los siguientes componentes a partir de sus plantillas:

### 3.1: Ingestión (Plantilla `ingestion_tpl.py`)
Encargada de leer y limpiar archivos.
*   **Carga:** Usa `PyMuPDFLoader` para leer archivos.
*   **Chunking:** Utiliza `RecursiveCharacterTextSplitter`. Particiones con tamaño y solapamiento controlado.

### 3.2: Recuperación (Plantilla `retrieval_tpl.py`)
Módulo encargado de la "Búsqueda Híbrida y Re-Ranking".
*   **Vectorial / Léxica:** Realiza cálculos de búsqueda por incrustación (Embeddings) combinados con búsquedas léxicas tipo BM25.
*   **Ensemble:** Utiliza un `EnsembleRetriever` ponderando búsquedas de densidad abstracta con exactitud de palabras clave.

### 3.3: Generación (Plantilla `generation_tpl.py`)
Pule el LLM implementando Grounding Restrictivo mediante un marco de Cadena LCEL.
*   **Restricciones de Halucinación:** Instrucciones estrictas usando Modelos Abiertos instanciados vía Ollama (`llama3.2:latest`, `nomic-embed-text`, etc.). Retorna su contenido en modo Streaming o Consolidado directamente al Orquestador (el `main.py` temporal generado).

## 4. Instrucciones de Uso (RAG Builder)

1.  Dejar los documentos globales en el directorio `./master_data/` como ficheros `.pdf`.
2.  Levantar o verificar la disponibilidad del backend de `Ollama` localmente (y tener los modelos en caché listos, típicamente `llama3.2` y `nomic-embed-text`).
3.  Correr `python rag_init.py`
4.  Nombrar un nuevo proyecto destino en el shell interactivo. (Esto clonará e iniciará una base en `./[nombre_elegido]/`)
5.  Una vez cargado, los fragmentos quedarán listos para consumir el RAG interactivo. Para culminar el proceso, introducir simplemente "salir" en la consola.