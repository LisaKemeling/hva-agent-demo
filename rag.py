from typing import Any
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict
from os import getenv

load_dotenv()

model = ChatOpenAI(api_key=getenv("OPENAI_API_KEY"), model=getenv("MODEL_NAME"), temperature=0.2)
embeddings = OpenAIEmbeddings(api_key=getenv("OPENAI_API_KEY"))

doc1 = """
Bell Pepper Nutrition Facts:
Bell peppers are exceptionally rich in vitamin C, providing about 150% of the daily value in a single red pepper.
They contain antioxidants like beta-carotene and lutein that support eye health.
One medium bell pepper has about 30 calories and 2.5g of fiber.
Bell peppers come in red, yellow, orange, and green varieties.
Red peppers are sweeter and more nutrient-dense than green peppers.
"""

doc2 = """
Health Benefits of Bell Peppers:
Bell peppers support heart health due to their high vitamin C and antioxidant content.
The capsaicin compounds in peppers may help reduce inflammation and joint pain.
Their fiber content aids digestive health and supports weight management.
Bell peppers contain folate, which is important for cell division and DNA synthesis.
Regular consumption may reduce the risk of type 2 diabetes and certain cancers.
Bell peppers are low in calories, making them excellent for weight loss diets.
"""

# Create vector store and add documents
vector_store = Chroma.from_texts(
    texts=[doc1, doc2],
    embedding=embeddings,
    collection_name="bell_pepper_docs"
)

# Define state
class State(TypedDict):
    question: str
    documents: list
    answer: str

# Node 1: Retrieve documents
def retrieve_documents(state: State) -> State:
    print(f"[RETRIEVE] Searching for: {state['question']}")
    docs = vector_store.similarity_search(state["question"], k=2)
    state["documents"] = [doc.page_content for doc in docs]
    print(f"[RETRIEVE] Found {len(state['documents'])} documents")
    return state

# Node 2: Generate answer from documents
def generate_answer(state: State) -> State:
    print("[GENERATE] Creating answer from documents...")
    context = "\n\n".join(state["documents"])
    
    prompt = f"""Based ONLY on these documents, answer the question.
Do not use any outside knowledge.

Documents:
{context}

Question: {state["question"]}

Answer:"""
    
    response = model.invoke(prompt)
    state["answer"] = response.content
    return state

# Build graph
graph = StateGraph(State)
graph.add_node("retrieve", retrieve_documents)
graph.add_node("generate", generate_answer)

# Connect nodes: START -> retrieve -> generate -> END
graph.add_edge(START, "retrieve")
graph.add_edge("retrieve", "generate")
graph.add_edge("generate", END)

# Compile the graph
compiled_graph = graph.compile()

if __name__ == "__main__":
    result = compiled_graph.invoke({
        "question": "What are the health benefits of bell peppers?",
        "documents": [],
        "answer": ""
    })
    print("\n[RESULT]")
    print(result["answer"])