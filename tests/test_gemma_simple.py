from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Using 2B model
llm = OllamaLLM(model="gemma2:2b", temperature=0)

system_prompt = (
    "Usa el texto para responder.\n\n"
    "TEXTO:\n{context}\n\n"
    "PREGUNTA: {question}\n"
    "RESPUESTA:"
)

context = "El helado de vainilla lleva leche, azúcar y vainilla."
question = "¿Qué ingredientes lleva el helado de vainilla?"

prompt = ChatPromptTemplate.from_template(system_prompt)
chain = prompt | llm | StrOutputParser()

response = chain.invoke({"context": context, "question": question})
print(f"Response: {response}")
