from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from app.core.config import settings
class AgentState(TypedDict, total=False):
    question: str
    context: list[dict]
    draft: str
    verified_answer: str

def build_graph(db):
    def retrieval_node(state):
        from app.retrieval.hybrid_search import retrieve
        return {"context":retrieve(db,state["question"])}
    def analysis_node(state):
        from google import genai
        if not settings.gemini_api_key: raise RuntimeError("Set GEMINI_API_KEY in .env")
        client=genai.Client(api_key=settings.gemini_api_key)
        evidence="\n\n".join(f"[Document {x['document_id']}, page {x.get('page_number')}]\n{x['content']}" for x in state.get("context",[]))
        prompt=f"Answer using only the evidence. If insufficient, say so. Cite document IDs and page numbers.\nQUESTION: {state['question']}\nEVIDENCE:\n{evidence}"
        response=client.models.generate_content(model=settings.gemini_model,contents=prompt)
        return {"draft":response.text or "I could not generate an answer."}
    def verification_node(state):
        from google import genai
        client=genai.Client(api_key=settings.gemini_api_key)
        evidence="\n\n".join(x["content"] for x in state.get("context",[]))
        prompt=f"Check whether the draft is supported by evidence. If unsupported, say the documents do not provide enough evidence. Return final answer only.\nQUESTION: {state['question']}\nEVIDENCE: {evidence}\nDRAFT: {state.get('draft','')}"
        response=client.models.generate_content(model=settings.gemini_model,contents=prompt)
        return {"verified_answer":response.text or state.get("draft","")}
    graph=StateGraph(AgentState)
    graph.add_node("retrieval",retrieval_node); graph.add_node("analysis",analysis_node); graph.add_node("verification",verification_node)
    graph.add_edge(START,"retrieval"); graph.add_edge("retrieval","analysis"); graph.add_edge("analysis","verification"); graph.add_edge("verification",END)
    return graph.compile()
