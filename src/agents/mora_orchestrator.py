"""
MORA Multi-Agent Orchestrator (Refactored)
Integrates NLU Agent → Semantic Agent → Ontology Agent → Synthesis Agent
"""

import json
import logging
from typing import Any, Dict, List, Optional, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END

from src.ontology.loader import OntologyLoader
from src.llm.openai_agent import OpenAIAgent

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """Shared state between agents."""
    user_query: str
    nlu_analysis: Dict[str, Any]
    semantic_translation: Dict[str, Any]
    ontology_results: List[Dict[str, Any]]
    analysis_results: Dict[str, Any]
    final_response: str
    citations: List[Dict[str, str]]
    messages: List[BaseMessage]
    confidence: float


class NLUAgent:
    """Natural Language Understanding Agent"""
    
    def __init__(self, llm_agent: OpenAIAgent):
        self.llm_agent = llm_agent
        self.name = "NLUAgent"
    
    def execute(self, state: AgentState) -> AgentState:
        """
        Analyze user query and extract structured information.
        """
        logger.info(f"[{self.name}] Processing query: {state['user_query']}")
        
        try:
            nlu_result = self.llm_agent.nlu_analyze_query(state['user_query'])
            state['nlu_analysis'] = nlu_result
            
            state['messages'].append(
                AIMessage(
                    content=f"[{self.name}] Analyzed query - Intent: {nlu_result.get('intent')}, Type: {nlu_result.get('query_type')}",
                    name=self.name
                )
            )
            
            logger.info(f"[{self.name}] ✓ Query analyzed successfully")
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state['nlu_analysis'] = {
                "intent": "unknown",
                "query_type": "other",
                "entities": [],
                "structured_query": state['user_query'],
                "confidence": 0.0
            }
            return state


class SemanticTranslationAgent:
    """Semantic Translation Agent - Converts queries to SPARQL/ontology queries"""
    
    def __init__(self, llm_agent: OpenAIAgent, ontology: OntologyLoader):
        self.llm_agent = llm_agent
        self.ontology = ontology
        self.name = "SemanticTranslationAgent"
    
    def execute(self, state: AgentState) -> AgentState:
        """
        Translate structured query to semantic/SPARQL queries.
        """
        logger.info(f"[{self.name}] Translating query to semantic format")
        
        try:
            # Get ontology context
            onto_context = self.ontology.get_ontology_context()
            
            # Translate query
            translation = self.llm_agent.semantic_translate_query(
                structured_query=state['nlu_analysis'],
                ontology_context=onto_context
            )
            
            state['semantic_translation'] = translation
            
            state['messages'].append(
                AIMessage(
                    content=f"[{self.name}] Translated to semantic query - Classes: {translation.get('ontology_classes')}",
                    name=self.name
                )
            )
            
            logger.info(f"[{self.name}] ✓ Query translated successfully")
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state['semantic_translation'] = {
                "sparql_query": "",
                "ontology_classes": [],
                "ontology_properties": [],
                "filters": [],
                "reasoning_required": False,
                "explanation": f"Error: {str(e)}"
            }
            return state


class OntologyAnalysisAgent:
    """Ontology Analysis Agent - Executes queries and applies reasoning"""
    
    def __init__(self, ontology: OntologyLoader):
        self.ontology = ontology
        self.name = "OntologyAnalysisAgent"
    
    def execute(self, state: AgentState) -> AgentState:
        """
        Execute ontology queries and extract results.
        """
        logger.info(f"[{self.name}] Querying ontology")
        
        try:
            results = []
            
            # Query based on semantic translation
            semantic = state['semantic_translation']
            classes = semantic.get('ontology_classes', [])
            
            for class_name in classes:
                class_results = self.ontology.query_class_instances(class_name)
                results.extend(class_results)
            
            # Apply reasoning if needed
            if semantic.get('reasoning_required'):
                self.ontology.activate_reasoner()
            
            state['ontology_results'] = results
            
            state['messages'].append(
                AIMessage(
                    content=f"[{self.name}] Found {len(results)} results from ontology",
                    name=self.name
                )
            )
            
            logger.info(f"[{self.name}] ✓ Ontology query completed - {len(results)} results")
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state['ontology_results'] = []
            return state


class AnalysisAgent:
    """Analysis Agent - Applies DL reasoning and extracts insights"""
    
    def __init__(self, llm_agent: OpenAIAgent, ontology: OntologyLoader):
        self.llm_agent = llm_agent
        self.ontology = ontology
        self.name = "AnalysisAgent"
    
    def execute(self, state: AgentState) -> AgentState:
        """
        Analyze results and apply reasoning.
        """
        logger.info(f"[{self.name}] Analyzing results")
        
        try:
            # Get ontology context
            onto_context = self.ontology.get_ontology_context()
            
            # Analyze results
            analysis = self.llm_agent.ontology_analyze_results(
                query=state['user_query'],
                results=state['ontology_results'],
                ontology_context=onto_context
            )
            
            state['analysis_results'] = analysis
            state['confidence'] = analysis.get('confidence', 0.7)
            
            # Extract citations
            citations = []
            for result in state['ontology_results']:
                citations.append({
                    "label": result.get('id', 'N/A'),
                    "iri": result.get('iri', 'N/A')
                })
            
            state['citations'] = citations
            
            state['messages'].append(
                AIMessage(
                    content=f"[{self.name}] Analysis complete - Confidence: {state['confidence']:.2f}",
                    name=self.name
                )
            )
            
            logger.info(f"[{self.name}] ✓ Analysis completed")
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state['analysis_results'] = {
                "direct_results": state['ontology_results'],
                "inferences": [],
                "validation": {"is_consistent": True, "issues": []},
                "clinical_significance": "Results from ontology",
                "confidence": 0.5
            }
            state['confidence'] = 0.5
            return state


class SynthesisAgent:
    """Synthesis Agent - Formats final response"""
    
    def __init__(self, llm_agent: OpenAIAgent):
        self.llm_agent = llm_agent
        self.name = "SynthesisAgent"
    
    def execute(self, state: AgentState) -> AgentState:
        """
        Format final response for healthcare professionals.
        """
        logger.info(f"[{self.name}] Formatting response")
        
        try:
            response = self.llm_agent.synthesis_format_response(
                original_query=state['user_query'],
                analysis_results=state['analysis_results'],
                citations=state['citations']
            )
            
            state['final_response'] = response
            
            state['messages'].append(
                AIMessage(
                    content=f"[{self.name}] Response formatted successfully",
                    name=self.name
                )
            )
            
            logger.info(f"[{self.name}] ✓ Response formatted")
            return state
            
        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state['final_response'] = f"Error formatting response: {str(e)}"
            return state


def create_mora_graph(ontology_path: str, openai_agent: OpenAIAgent) -> StateGraph:
    """
    Create the MORA agent graph.
    
    Args:
        ontology_path: Path to ontology file
        openai_agent: OpenAI agent instance
    
    Returns:
        Compiled StateGraph
    """
    # Load ontology
    ontology = OntologyLoader(ontology_path)
    
    # Create agents
    nlu_agent = NLUAgent(openai_agent)
    semantic_agent = SemanticTranslationAgent(openai_agent, ontology)
    ontology_agent = OntologyAnalysisAgent(ontology)
    analysis_agent = AnalysisAgent(openai_agent, ontology)
    synthesis_agent = SynthesisAgent(openai_agent)
    
    # Create graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("nlu", nlu_agent.execute)
    graph.add_node("semantic", semantic_agent.execute)
    graph.add_node("ontology", ontology_agent.execute)
    graph.add_node("analysis", analysis_agent.execute)
    graph.add_node("synthesis", synthesis_agent.execute)
    
    # Add edges
    graph.add_edge("nlu", "semantic")
    graph.add_edge("semantic", "ontology")
    graph.add_edge("ontology", "analysis")
    graph.add_edge("analysis", "synthesis")
    graph.add_edge("synthesis", END)
    
    # Set entry point
    graph.set_entry_point("nlu")
    
    return graph.compile()


def run_mora_query(query: str, 
                  ontology_path: str, 
                  openai_agent: OpenAIAgent) -> Dict[str, Any]:
    """
    Run a query through the MORA system.
    
    Args:
        query: User query
        ontology_path: Path to ontology
        openai_agent: OpenAI agent instance
    
    Returns:
        Dictionary with results
    """
    # Create graph
    graph = create_mora_graph(ontology_path, openai_agent)
    
    # Initialize state
    initial_state: AgentState = {
        "user_query": query,
        "nlu_analysis": {},
        "semantic_translation": {},
        "ontology_results": [],
        "analysis_results": {},
        "final_response": "",
        "citations": [],
        "messages": [HumanMessage(content=query)],
        "confidence": 0.0
    }
    
    # Run graph
    result = graph.invoke(initial_state)
    
    return {
        "query": query,
        "response": result.get('final_response', ''),
        "confidence": result.get('confidence', 0.0),
        "citations": result.get('citations', []),
        "nlu_analysis": result.get('nlu_analysis', {}),
        "semantic_translation": result.get('semantic_translation', {}),
        "ontology_results": result.get('ontology_results', []),
        "analysis_results": result.get('analysis_results', {}),
        "messages": [str(m) for m in result.get('messages', [])]
    }
