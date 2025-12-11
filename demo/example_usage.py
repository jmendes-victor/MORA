"""
Example Usage of MORA Refactored System
Demonstrates the complete NLU → Semantic → Ontology → Analysis → Synthesis pipeline
"""

import sys
import json
from pathlib import Path

# Setup paths
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import ONTOLOGY_PATH
from src.llm.openai_agent import get_openai_agent
from src.agents.mora_orchestrator import run_mora_query


def example_1_simple_query():
    """Example 1: Simple patient query"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Simple Patient Query")
    print("="*70)
    
    query = "Show me all patients in the system"
    print(f"\nQuery: {query}\n")
    
    try:
        openai_agent = get_openai_agent()
        result = run_mora_query(query, str(ONTOLOGY_PATH), openai_agent)
        
        print(f"Response:\n{result['response']}\n")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"NLU Intent: {result['nlu_analysis'].get('intent')}")
        print(f"Query Type: {result['nlu_analysis'].get('query_type')}")
        
    except Exception as e:
        print(f"Error: {e}")


def example_2_disease_query():
    """Example 2: Disease-specific query"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Disease-Specific Query")
    print("="*70)
    
    query = "What are the different types of tuberculosis in the ontology?"
    print(f"\nQuery: {query}\n")
    
    try:
        openai_agent = get_openai_agent()
        result = run_mora_query(query, str(ONTOLOGY_PATH), openai_agent)
        
        print(f"Response:\n{result['response']}\n")
        print(f"Confidence: {result['confidence']:.2%}")
        
        if result['ontology_results']:
            print(f"\nOntology Results ({len(result['ontology_results'])} items):")
            for item in result['ontology_results'][:3]:
                print(f"  - {item.get('id')}: {item.get('iri')}")
        
    except Exception as e:
        print(f"Error: {e}")


def example_3_clinical_query():
    """Example 3: Clinical analysis query"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Clinical Analysis Query")
    print("="*70)
    
    query = "What treatments are available for active tuberculosis?"
    print(f"\nQuery: {query}\n")
    
    try:
        openai_agent = get_openai_agent()
        result = run_mora_query(query, str(ONTOLOGY_PATH), openai_agent)
        
        print(f"Response:\n{result['response']}\n")
        print(f"Confidence: {result['confidence']:.2%}")
        
        if result['analysis_results']:
            print(f"\nAnalysis Results:")
            print(f"  Clinical Significance: {result['analysis_results'].get('clinical_significance')}")
            inferences = result['analysis_results'].get('inferences', [])
            print(f"  Inferences: {len(inferences)} found")
        
    except Exception as e:
        print(f"Error: {e}")


def example_4_detailed_flow():
    """Example 4: Show complete agent flow"""
    print("\n" + "="*70)
    print("EXAMPLE 4: Complete Agent Flow Details")
    print("="*70)
    
    query = "List patients with MDR-TB"
    print(f"\nQuery: {query}\n")
    
    try:
        openai_agent = get_openai_agent()
        result = run_mora_query(query, str(ONTOLOGY_PATH), openai_agent)
        
        print("AGENT FLOW:")
        print("-" * 70)
        
        print("\n1. NLU AGENT (Natural Language Understanding):")
        nlu = result['nlu_analysis']
        print(f"   - Intent: {nlu.get('intent')}")
        print(f"   - Query Type: {nlu.get('query_type')}")
        print(f"   - Entities: {nlu.get('entities')}")
        print(f"   - Confidence: {nlu.get('confidence'):.2%}")
        
        print("\n2. SEMANTIC TRANSLATION AGENT:")
        semantic = result['semantic_translation']
        print(f"   - Ontology Classes: {semantic.get('ontology_classes')}")
        print(f"   - Ontology Properties: {semantic.get('ontology_properties')}")
        print(f"   - Reasoning Required: {semantic.get('reasoning_required')}")
        
        print("\n3. ONTOLOGY ANALYSIS AGENT:")
        print(f"   - Results Found: {len(result['ontology_results'])}")
        for item in result['ontology_results'][:2]:
            print(f"     • {item.get('id')}")
        
        print("\n4. ANALYSIS AGENT:")
        analysis = result['analysis_results']
        print(f"   - Direct Results: {len(analysis.get('direct_results', []))}")
        print(f"   - Inferences: {len(analysis.get('inferences', []))}")
        print(f"   - Validation: {analysis.get('validation', {}).get('is_consistent')}")
        
        print("\n5. SYNTHESIS AGENT:")
        print(f"   - Final Response Generated")
        print(f"   - Citations: {len(result['citations'])}")
        print(f"   - Overall Confidence: {result['confidence']:.2%}")
        
        print("\n" + "-" * 70)
        print("FINAL RESPONSE:")
        print("-" * 70)
        print(f"\n{result['response']}\n")
        
    except Exception as e:
        print(f"Error: {e}")


def example_5_agent_capabilities():
    """Example 5: Demonstrate agent capabilities"""
    print("\n" + "="*70)
    print("EXAMPLE 5: Agent Capabilities Demonstration")
    print("="*70)
    
    try:
        openai_agent = get_openai_agent()
        
        print("\nNLU Agent - Query Classification:")
        print("-" * 70)
        test_queries = [
            "Show all patients",
            "What is tuberculosis?",
            "List available medications",
            "Patients with active TB",
        ]
        
        for q in test_queries:
            query_type = openai_agent.classify_query_type(q)
            print(f"  '{q}' → Type: {query_type}")
        
        print("\nNLU Agent - Entity Extraction:")
        print("-" * 70)
        sample_query = "Patient P001 has MDR-TB and is taking isoniazid"
        entities = openai_agent.extract_entities(sample_query)
        print(f"Query: {sample_query}")
        print(f"Extracted Entities:")
        for entity in entities:
            print(f"  - {entity.get('type')}: {entity.get('value')}")
        
    except Exception as e:
        print(f"Error: {e}")


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("MORA REFACTORED SYSTEM - USAGE EXAMPLES")
    print("="*70)
    
    try:
        # Check if OpenAI API is configured
        openai_agent = get_openai_agent()
        if not openai_agent.client:
            print("\n⚠️  WARNING: OpenAI API not configured!")
            print("Set OPENAI_API_KEY environment variable to run examples.")
            return
        
        # Run examples
        example_1_simple_query()
        example_2_disease_query()
        example_3_clinical_query()
        example_4_detailed_flow()
        example_5_agent_capabilities()
        
        print("\n" + "="*70)
        print("All examples completed!")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
