"""
MORA Web Frontend - Flask Backend
Provides REST API for the MORA Multi-Agent System
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS

# Setup paths
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import ONTOLOGY_PATH, PROJECT_ROOT, LOG_LEVEL
from src.llm.openai_agent import get_openai_agent
from src.agents.mora_orchestrator import run_mora_query
from src.ontology.loader import OntologyLoader

# Configure logging
logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')
CORS(app)

# Global variables
openai_agent = None
ontology_loader = None
conversation_history = []


def init_system():
    """Initialize the MORA system."""
    global openai_agent, ontology_loader
    
    try:
        logger.info("Initializing MORA system...")
        
        # Initialize OpenAI agent
        openai_agent = get_openai_agent()
        if not openai_agent.client:
            raise Exception("OpenAI API key not configured")
        
        # Initialize ontology loader
        ontology_loader = OntologyLoader(str(ONTOLOGY_PATH))
        
        logger.info("✓ MORA system initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error initializing system: {e}")
        return False


@app.route('/')
def index():
    """Render main page."""
    return render_template('index.html')


@app.route('/api/status')
def get_status():
    """Get system status."""
    global openai_agent, ontology_loader
    
    status = {
        "system": "MORA Multi-Agent System",
        "version": "1.0.0",
        "status": "online" if openai_agent else "offline",
        "agents": [
            {"name": "NLU Agent", "status": "active", "description": "Natural Language Understanding"},
            {"name": "Semantic Translation Agent", "status": "active", "description": "Query to SPARQL/Ontology"},
            {"name": "Ontology Analysis Agent", "status": "active", "description": "DL Reasoning & Query Execution"},
            {"name": "Analysis Agent", "status": "active", "description": "Clinical Reasoning"},
            {"name": "Synthesis Agent", "status": "active", "description": "Response Formatting"}
        ],
        "ontology": {
            "loaded": ontology_loader is not None,
            "path": str(ONTOLOGY_PATH) if ontology_loader else None
        },
        "llm": {
            "provider": "OpenAI",
            "model": openai_agent.model if openai_agent else None
        }
    }
    
    return jsonify(status)


@app.route('/api/ontology/stats')
def get_ontology_stats():
    """Get ontology statistics."""
    global ontology_loader
    
    if not ontology_loader:
        return jsonify({"error": "Ontology not loaded"}), 500
    
    try:
        stats = ontology_loader.get_statistics()
        context = ontology_loader.get_ontology_context()
        
        return jsonify({
            "statistics": stats,
            "context": context
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/ontology/classes')
def get_ontology_classes():
    """Get all ontology classes."""
    global ontology_loader
    
    if not ontology_loader:
        return jsonify({"error": "Ontology not loaded"}), 500
    
    try:
        classes = []
        for cls in ontology_loader.onto.classes():
            classes.append({
                "name": cls.name,
                "iri": str(cls.iri),
                "instances_count": len(list(cls.instances()))
            })
        
        return jsonify({"classes": classes})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/ontology/individuals')
def get_ontology_individuals():
    """Get all individuals from ontology."""
    global ontology_loader
    
    if not ontology_loader:
        return jsonify({"error": "Ontology not loaded"}), 500
    
    try:
        individuals = []
        for ind in ontology_loader.onto.individuals():
            ind_classes = [cls.name for cls in ind.is_a if hasattr(cls, 'name')]
            individuals.append({
                "name": ind.name,
                "iri": str(ind.iri),
                "classes": ind_classes
            })
        
        return jsonify({"individuals": individuals})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/query', methods=['POST'])
def process_query():
    """Process a user query through the MORA system."""
    global openai_agent, conversation_history
    
    if not openai_agent:
        return jsonify({"error": "System not initialized"}), 500
    
    data = request.json
    query = data.get('query', '')
    
    if not query:
        return jsonify({"error": "Query is required"}), 400
    
    try:
        logger.info(f"Processing query: {query}")
        
        # Run query through MORA
        result = run_mora_query(query, str(ONTOLOGY_PATH), openai_agent)
        
        # Create response object
        response = {
            "query": query,
            "response": result.get('response', ''),
            "confidence": result.get('confidence', 0.0),
            "timestamp": datetime.now().isoformat(),
            "details": {
                "nlu_analysis": result.get('nlu_analysis', {}),
                "semantic_translation": result.get('semantic_translation', {}),
                "ontology_results": result.get('ontology_results', []),
                "analysis_results": result.get('analysis_results', {}),
                "citations": result.get('citations', [])
            },
            "agent_messages": result.get('messages', [])
        }
        
        # Add to conversation history
        conversation_history.append({
            "role": "user",
            "content": query,
            "timestamp": datetime.now().isoformat()
        })
        conversation_history.append({
            "role": "assistant",
            "content": result.get('response', ''),
            "confidence": result.get('confidence', 0.0),
            "timestamp": datetime.now().isoformat()
        })
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/history')
def get_history():
    """Get conversation history."""
    return jsonify({"history": conversation_history})


@app.route('/api/history/clear', methods=['POST'])
def clear_history():
    """Clear conversation history."""
    global conversation_history
    conversation_history = []
    return jsonify({"status": "cleared"})


@app.route('/api/suggestions')
def get_suggestions():
    """Get query suggestions."""
    suggestions = [
        {
            "category": "Pacientes",
            "queries": [
                "Quais são todos os pacientes cadastrados?",
                "Mostre pacientes com tuberculose ativa",
                "Quais pacientes têm TB resistente?",
                "Listar pacientes com TB latente"
            ]
        },
        {
            "category": "Tuberculose",
            "queries": [
                "Quais são os tipos de tuberculose?",
                "O que é TB multirresistente (MDR-TB)?",
                "Explique a tuberculose latente",
                "Quais são as formas de TB resistente?"
            ]
        },
        {
            "category": "Sintomas",
            "queries": [
                "Quais são os sintomas da tuberculose?",
                "Sintomas de TB pulmonar",
                "Sintomas de TB extrapulmonar",
                "Sinais de alerta para TB"
            ]
        },
        {
            "category": "Tratamentos",
            "queries": [
                "Quais tratamentos estão disponíveis?",
                "Lista de medicamentos anti-TB",
                "Qual é o esquema básico de tratamento?",
                "Tratamento para TB resistente"
            ]
        },
        {
            "category": "Diagnóstico",
            "queries": [
                "Como diagnosticar tuberculose?",
                "Quais exames são usados?",
                "O que é o teste de Mantoux?",
                "Quando fazer cultura de escarro?"
            ]
        }
    ]
    
    return jsonify({"suggestions": suggestions})


@app.route('/api/agents')
def get_agents_info():
    """Get detailed information about all agents."""
    agents = [
        {
            "id": "nlu",
            "name": "NLU Agent",
            "fullName": "Natural Language Understanding Agent",
            "description": "Analisa perguntas em linguagem natural e extrai informações estruturadas",
            "capabilities": [
                "Extração de intenção",
                "Identificação de entidades",
                "Classificação de tipo de consulta",
                "Análise de confiança"
            ],
            "icon": "🧠",
            "color": "#6366f1"
        },
        {
            "id": "semantic",
            "name": "Semantic Agent",
            "fullName": "Semantic Translation Agent",
            "description": "Traduz consultas estruturadas para SPARQL e queries ontológicas",
            "capabilities": [
                "Geração de SPARQL",
                "Mapeamento de classes OWL",
                "Tradução semântica",
                "Estruturação de filtros"
            ],
            "icon": "🔄",
            "color": "#8b5cf6"
        },
        {
            "id": "ontology",
            "name": "Ontology Agent",
            "fullName": "Ontology Analysis Agent",
            "description": "Executa consultas na ontologia e aplica raciocínio DL",
            "capabilities": [
                "Execução de queries SPARQL",
                "Raciocínio Description Logic",
                "Inferência de conhecimento",
                "Validação de consistência"
            ],
            "icon": "🔍",
            "color": "#a855f7"
        },
        {
            "id": "analysis",
            "name": "Analysis Agent",
            "fullName": "Clinical Analysis Agent",
            "description": "Aplica raciocínio clínico aos resultados",
            "capabilities": [
                "Análise clínica",
                "Identificação de padrões",
                "Geração de insights",
                "Cálculo de confiança"
            ],
            "icon": "📊",
            "color": "#d946ef"
        },
        {
            "id": "synthesis",
            "name": "Synthesis Agent",
            "fullName": "Response Synthesis Agent",
            "description": "Formata respostas profissionais para profissionais de saúde",
            "capabilities": [
                "Formatação de respostas",
                "Citação de fontes",
                "Explicação de raciocínio",
                "Recomendações clínicas"
            ],
            "icon": "✨",
            "color": "#ec4899"
        }
    ]
    
    return jsonify({"agents": agents})


@app.route('/api/test', methods=['POST'])
def run_test_flow():
    """Run test flow with sample queries."""
    global openai_agent
    
    if not openai_agent:
        return jsonify({"error": "System not initialized"}), 500
    
    test_queries = [
        "Quais são todos os pacientes?",
        "Tipos de tuberculose",
        "Tratamentos disponíveis"
    ]
    
    results = []
    for query in test_queries:
        try:
            result = run_mora_query(query, str(ONTOLOGY_PATH), openai_agent)
            results.append({
                "query": query,
                "success": True,
                "response": result.get('response', '')[:200] + "...",
                "confidence": result.get('confidence', 0.0)
            })
        except Exception as e:
            results.append({
                "query": query,
                "success": False,
                "error": str(e)
            })
    
    return jsonify({"test_results": results})


if __name__ == '__main__':
    # Initialize system
    if init_system():
        print("\n" + "="*60)
        print("  MORA Multi-Agent System - Web Interface")
        print("  Access: http://localhost:5000")
        print("="*60 + "\n")
        
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("Failed to initialize MORA system")
        sys.exit(1)
