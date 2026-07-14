from __future__ import annotations

import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, StateGraph

from schemas.state import ResumeState
from agents.nodes import (
    jd_parser_node,
    scorer_node,
    recommender_node,
    proposer_node,
    updater_node,
    verifier_node,
)
from config import DB_PATH

# Max 3 evaluator cycles, target score 8.0
MAX_ITERATIONS = 3
SCORE_THRESHOLD = 8.0


def should_continue_after_score(state: ResumeState) -> str:
    """After scorer: stop if score >= 8.0 or we've done 3 cycles."""
    if state["overall_score"] >= SCORE_THRESHOLD:
        return END
    if state["iteration_count"] >= MAX_ITERATIONS:
        return END
    return "recommender_node"


def should_continue_after_update(state: ResumeState) -> str:
    """After updater: if more pending changes, go back to proposer. Else verify."""
    if state.get("pending_changes"):
        return "proposer_node"
    return "verifier_node"


def build_graph() -> StateGraph:
    graph = StateGraph(ResumeState)

    # Register all nodes
    graph.add_node("jd_parser_node", jd_parser_node)
    graph.add_node("scorer_node", scorer_node)
    graph.add_node("recommender_node", recommender_node)
    graph.add_node("proposer_node", proposer_node)
    graph.add_node("updater_node", updater_node)
    graph.add_node("verifier_node", verifier_node)

    # Entry: parse JD first (runs once)
    graph.set_entry_point("jd_parser_node")
    graph.add_edge("jd_parser_node", "scorer_node")

    # After scorer: continue or stop
    graph.add_conditional_edges(
        "scorer_node",
        should_continue_after_score,
        {
            "recommender_node": "recommender_node",
            END: END,
        },
    )

    # Recommender → Proposer → Updater (interrupt before updater)
    graph.add_edge("recommender_node", "proposer_node")
    graph.add_edge("proposer_node", "updater_node")

    # After updater: more pending → proposer, else → verifier
    graph.add_conditional_edges(
        "updater_node",
        should_continue_after_update,
        {
            "proposer_node": "proposer_node",
            "verifier_node": "verifier_node",
        },
    )

    # After verifier: loop back to scorer for re-evaluation
    graph.add_edge("verifier_node", "scorer_node")

    return graph


# Compile with SQLite persistence and human-in-the-loop interrupt
_conn = sqlite3.connect(DB_PATH, check_same_thread=False)
_checkpointer = SqliteSaver(_conn)

graph = build_graph().compile(
    checkpointer=_checkpointer,
    interrupt_before=["updater_node"],
)
