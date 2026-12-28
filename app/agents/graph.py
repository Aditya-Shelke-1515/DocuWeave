
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.core.config import settings


class AgentState(TypedDict, total=False):
    question: str
    context: list[dict]
    draft: str
    verified_answer: str


def build_graph(db):

    # --------------------------------------------------
    # 1. RETRIEVAL NODE
    # --------------------------------------------------

    def retrieval_node(state):
        from app.retrieval.hybrid_search import retrieve

        context = retrieve(db, state["question"])

        return {
            "context": context
        }

    # --------------------------------------------------
    # 2. ANALYSIS NODE
    # --------------------------------------------------

    def analysis_node(state):
        from google import genai

        if not settings.gemini_api_key:
            raise RuntimeError("Set GEMINI_API_KEY in .env")

        client = genai.Client(api_key=settings.gemini_api_key)

        evidence = "\n\n".join(
            f"[Document {x['document_id']}, page {x.get('page_number')}]\n"
            f"{x['content']}"
            for x in state.get("context", [])
        )

        prompt = f"""
You are a document question-answering agent.

Answer the user's question using only the provided document evidence.

INSTRUCTIONS:

1. Identify and use all relevant information in the evidence.

2. Do not reject relevant information merely because the
   exact wording or acronym in the question is absent.

3. If the evidence contains the requested information but
   does not explicitly establish the project's name, provide
   the information and briefly mention this limitation.

4. Do not invent facts or make unsupported associations.

5. Include all requested points without omitting any.

6. Cite every relevant source using exactly this format:
   [Document UUID, page N]

   Replace UUID with the actual document ID and N with
   the actual page number from the evidence.

7. Do not use alternative citation formats.

8. If the evidence genuinely does not contain the requested
   information, clearly state that the documents do not
   provide enough evidence.

QUESTION:

{state['question']}

EVIDENCE:

{evidence}

"""

        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt
        )

        return {
            "draft": response.text or "I could not generate an answer."
        }

    # --------------------------------------------------
    # 3. VERIFICATION NODE
    # --------------------------------------------------

    def verification_node(state):
        from google import genai

        client = genai.Client(api_key=settings.gemini_api_key)

        evidence = "\n\n".join(
            f"[Document {x['document_id']}, page {x.get('page_number')}]\n"
            f"{x['content']}"
            for x in state.get("context", [])
        )

        draft = state.get("draft", "")

        prompt = f"""
You are an evidence verification agent.

Check whether the draft answer is fully supported by
the provided document evidence.

RULES:

1. If the entire draft is supported by the evidence,
   return the EXACT original draft unchanged.

2. Do not summarize, rewrite, shorten, or replace a
   supported draft with a verification statement.

3. Do not reject a supported answer just because the
   exact acronym or terminology in the question is absent
   from the document.

4. If the draft makes unsupported claims, return only:

   The documents do not provide enough evidence.

5. Do not add explanations about your verification decision.

QUESTION:

{state['question']}

EVIDENCE:

{evidence}

DRAFT:

{draft}

"""

        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt
        )

        return {
            "verified_answer": response.text or draft
        }

    # --------------------------------------------------
    # 4. BUILD LANGGRAPH WORKFLOW
    # --------------------------------------------------

    graph = StateGraph(AgentState)

    graph.add_node("retrieval", retrieval_node)
    graph.add_node("analysis", analysis_node)
    graph.add_node("verification", verification_node)

    graph.add_edge(START, "retrieval")
    graph.add_edge("retrieval", "analysis")
    graph.add_edge("analysis", "verification")
    graph.add_edge("verification", END)

    return graph.compile()
