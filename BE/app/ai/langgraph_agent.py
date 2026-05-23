import json
from typing import Dict, Any, TypedDict
from datetime import date
import re

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END

from app.ai.tools import (
    log_interaction_tool,
    edit_interaction_tool,
    suggest_next_best_action_tool,
    compliance_check_tool,
)


class AgentState(TypedDict):
    message: str
    session_id: str
    current_form_data: Dict[str, Any]
    response: str
    extracted_data: Dict[str, Any]
    form_updates: Dict[str, Any]
    tool_results: Dict[str, Any]
    next_best_action: str
    compliance_status: Dict[str, Any]


class HCPInteractionAgent:
    def __init__(self, groq_api_key: str):
        self.llm = ChatGroq(
            api_key=groq_api_key,
            model="llama-3.3-70b-versatile",
            temperature=0,
        )
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("extract_interaction", self.extract_interaction)
        workflow.add_node("run_tools", self.run_tools)

        workflow.set_entry_point("extract_interaction")
        workflow.add_edge("extract_interaction", "run_tools")
        workflow.add_edge("run_tools", END)

        return workflow.compile()

    async def extract_interaction(self, state: AgentState) -> AgentState:
        today = date.today().isoformat()
        message = state["message"]

        # ✅ Read from state — not from self
        existing_data = state.get("current_form_data") or {}

        # ----------------------------------------------------------
        # Detect whether current form already contains real data
        # ----------------------------------------------------------
        has_existing_data = False

        if existing_data:
            for value in existing_data.values():
                if isinstance(value, list) and len(value) > 0:
                    has_existing_data = True
                    break
                if isinstance(value, str) and value.strip():
                    has_existing_data = True
                    break

        # ----------------------------------------------------------
        # Detect conversational edit keywords
        # ----------------------------------------------------------
        has_edit_keyword = bool(
            re.search(
                r"\b(change|add|update|modify|remove)\b",
                message,
                re.IGNORECASE,
            )
        )

        is_edit_command = has_existing_data and has_edit_keyword

        # Debug logs
        print("=" * 80)
        print("MESSAGE:", message)
        print("EXISTING DATA:", existing_data)
        print("HAS EXISTING DATA:", has_existing_data)
        print("HAS EDIT KEYWORD:", has_edit_keyword)
        print("IS EDIT COMMAND:", is_edit_command)
        print("=" * 80)

        default_data = {
            "hcp_id": "",
            "interaction_date": today,
            "topics_discussed": "",
            "products_discussed": [],
            "sentiment": "neutral",
            "follow_up_actions": [],
        }

        # ==========================================================
        # CASE 1: Conversational Edit
        # ==========================================================
        if is_edit_command:
            merged = json.loads(json.dumps(existing_data))

            for key, value in default_data.items():
                if key not in merged:
                    merged[key] = value

            if not merged.get("interaction_date"):
                merged["interaction_date"] = today

            if isinstance(merged.get("products_discussed"), str):
                merged["products_discussed"] = (
                    [merged["products_discussed"]]
                    if merged["products_discussed"].strip()
                    else []
                )

            if isinstance(merged.get("follow_up_actions"), str):
                merged["follow_up_actions"] = (
                    [merged["follow_up_actions"]]
                    if merged["follow_up_actions"].strip()
                    else []
                )

            # Change sentiment
            sentiment_match = re.search(
                r"change\s+the\s+sentiment\s+to\s+(positive|neutral|negative)",
                message,
                re.IGNORECASE,
            )
            if sentiment_match:
                merged["sentiment"] = sentiment_match.group(1).lower()

            # Add product
            product_match = re.search(
                r"add\s+(.+?)\s+to\s+products\s+discussed",
                message,
                re.IGNORECASE,
            )
            if product_match:
                new_product = product_match.group(1).strip()
                if not isinstance(merged["products_discussed"], list):
                    merged["products_discussed"] = []
                if new_product and new_product not in merged["products_discussed"]:
                    merged["products_discussed"].append(new_product)

            # Add follow-up action
            followup_match = re.search(
                r"add\s+(?:a\s+)?follow[- ]?up action\s+to\s+(.+)",
                message,
                re.IGNORECASE,
            )
            if followup_match:
                new_action = followup_match.group(1).strip()
                if not isinstance(merged["follow_up_actions"], list):
                    merged["follow_up_actions"] = []
                if new_action and new_action not in merged["follow_up_actions"]:
                    merged["follow_up_actions"].append(new_action)

            # Remove product
            remove_product_match = re.search(
                r"remove\s+(.+?)\s+from\s+products\s+discussed",
                message,
                re.IGNORECASE,
            )
            if remove_product_match:
                product_to_remove = remove_product_match.group(1).strip()
                merged["products_discussed"] = [
                    p for p in merged["products_discussed"]
                    if p.lower() != product_to_remove.lower()
                ]

        # ==========================================================
        # CASE 2: New Interaction (Use LLM)
        # ==========================================================
        else:
            prompt = ChatPromptTemplate.from_template(
                """
You are an AI assistant for pharmaceutical field representatives.

Today's date is {today}.

Extract structured information from the interaction notes.

IMPORTANT RULES:
1. If the interaction mentions "today", use {today}.
2. If no date is explicitly mentioned, assume the interaction happened on {today}.
3. interaction_date MUST always be in YYYY-MM-DD format.
4. Return ONLY valid JSON.
5. If any field cannot be determined:
   - Use "" for text fields.
   - Use [] for list fields.
6. Never return placeholders such as:
   - "Not specified"
   - "Unknown"
   - "N/A"
   - "No discussion summary available"
7. topics_discussed should contain a concise summary.
8. hcp_id should contain the doctor's name exactly as mentioned.
9. products_discussed should include all products mentioned.
10. follow_up_actions should include all requested actions.

Required JSON structure:

{{
  "hcp_id": "",
  "interaction_date": "YYYY-MM-DD",
  "topics_discussed": "",
  "products_discussed": [],
  "sentiment": "positive|neutral|negative",
  "follow_up_actions": []
}}

Interaction Notes:
{message}
"""
            )

            chain = prompt | self.llm
            result = await chain.ainvoke({"message": message, "today": today})

            content = result.content.strip()

            if content.startswith("```"):
                content = (
                    content.replace("```json", "").replace("```", "").strip()
                )

            try:
                merged = json.loads(content)
            except Exception:
                merged = dict(default_data)

            for key, value in default_data.items():
                if key not in merged:
                    merged[key] = value

        # ==========================================================
        # Final Validation
        # ==========================================================
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(merged.get("interaction_date", ""))):
            merged["interaction_date"] = today

        if isinstance(merged.get("products_discussed"), str):
            merged["products_discussed"] = (
                [merged["products_discussed"]]
                if merged["products_discussed"].strip()
                else []
            )

        if isinstance(merged.get("follow_up_actions"), str):
            merged["follow_up_actions"] = (
                [merged["follow_up_actions"]]
                if merged["follow_up_actions"].strip()
                else []
            )

        state["response"] = "I extracted the interaction details and auto-filled the form."
        state["extracted_data"] = merged
        state["form_updates"] = merged

        return state

    async def process_message(
        self,
        message: str,
        session_id: str,
        current_form_data: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:

        # ✅ Log what we actually received from the request
        print("=" * 80)
        print("CURRENT FORM DATA RECEIVED IN process_message:")
        print(current_form_data)
        print("=" * 80)

        initial_state: AgentState = {
            "message": message,
            "session_id": session_id,
            "current_form_data": current_form_data or {},  # ✅ passed through state
            "response": "",
            "extracted_data": {},
            "form_updates": {},
            "tool_results": {},
            "next_best_action": "",
            "compliance_status": {},
        }

        result = await self.graph.ainvoke(initial_state)

        if not result.get("tool_results"):
            result = await self.run_tools(result)

        return {
            "response": result["response"],
            "extracted_data": result["extracted_data"],
            "form_updates": result["form_updates"],
            "tool_results": result.get("tool_results", {}),
            "next_best_action": result.get("next_best_action", ""),
            "compliance_status": result.get("compliance_status", {}),
        }

    async def run_tools(self, state: AgentState) -> AgentState:
        extracted = state["extracted_data"]

        log_result = await log_interaction_tool(extracted)
        edit_result = await edit_interaction_tool(extracted)
        recommendation_result = await suggest_next_best_action_tool(extracted)
        compliance_result = await compliance_check_tool(extracted)

        state["tool_results"] = {
            "log_interaction": log_result,
            "edit_interaction": edit_result,
            "suggest_next_best_action": recommendation_result,
            "compliance_check": compliance_result,
        }

        state["next_best_action"] = recommendation_result.get("recommendation", "")
        state["compliance_status"] = compliance_result

        if state["next_best_action"]:
            state["response"] = (
                "I extracted the interaction details and "
                "auto-filled the form. Recommended next action: "
                f"{state['next_best_action']}"
            )

        return state


def create_agent(groq_api_key: str) -> HCPInteractionAgent:
    return HCPInteractionAgent(groq_api_key)