"""
MORA CLI Interface - Interactive Demo
Refactored with NLU Agent + Semantic Translation + Ontology Analysis
"""

import logging
import sys
import json
from pathlib import Path
from typing import Optional

# Setup paths
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import ONTOLOGY_PATH, PROJECT_ROOT, LOG_LEVEL
from src.llm.openai_agent import get_openai_agent
from src.agents.mora_orchestrator import run_mora_query

# Configure logging
logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(PROJECT_ROOT / "logs" / "mora_cli.log", encoding='utf-8'),
    ]
)

logger = logging.getLogger(__name__)


class Colors:
    """ANSI color codes for console."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_banner():
    """Display MORA banner."""
    banner = f"""{Colors.HEADER}{Colors.BOLD}
===============================================================
              MORA Multi-Agent System (Refactored)
          Tuberculosis Surveillance & Analysis
        LLM-Powered NLU + Semantic Translation + DL Reasoning
==============================================================={Colors.ENDC}

{Colors.OKCYAN}Multi-Agent Architecture:{Colors.ENDC}
  1. NLU Agent → Analyzes natural language queries
  2. Semantic Translation Agent → Converts to SPARQL/ontology queries
  3. Ontology Analysis Agent → Executes queries with DL reasoning
  4. Analysis Agent → Applies clinical reasoning
  5. Synthesis Agent → Formats professional responses

"""
    print(banner)


def print_help():
    """Display help message."""
    help_text = f"""
{Colors.BOLD}Available Commands:{Colors.ENDC}

  {Colors.OKGREEN}query <question>{Colors.ENDC}
    Ask a question in natural language. Examples:
    
    {Colors.OKCYAN}Patients:{Colors.ENDC}
    - query all patients
    - query patients with active TB
    - query patients with MDR-TB
    
    {Colors.OKCYAN}Tuberculosis:{Colors.ENDC}
    - query types of tuberculosis
    - query resistant TB
    - query latent TB
    
    {Colors.OKCYAN}Clinical:{Colors.ENDC}
    - query symptoms
    - query available treatments
    - query anti-TB medications
    
  {Colors.OKGREEN}inspect-onto{Colors.ENDC}
    Inspect the loaded MORA ontology
    Shows: classes, properties, individuals, statistics

  {Colors.OKGREEN}test-flow{Colors.ENDC}
    Execute complete test flow with sample queries

  {Colors.OKGREEN}help{Colors.ENDC}
    Display this help message

  {Colors.OKGREEN}exit/quit{Colors.ENDC}
    Exit the system

{Colors.WARNING}[TIP]{Colors.ENDC}: The system uses OpenAI's LLM to understand natural language
and translate it to ontology queries automatically.
"""
    print(help_text)


def load_system():
    """Load the MORA system."""
    print(f"{Colors.OKCYAN}[*] Initializing MORA...{Colors.ENDC}")
    
    try:
        print(f"{Colors.OKCYAN}[*] Loading ontology from: {ONTOLOGY_PATH}{Colors.ENDC}")
        
        # Initialize OpenAI agent
        try:
            openai_agent = get_openai_agent()
            if not openai_agent.client:
                raise Exception("OpenAI API key not configured")
            print(f"{Colors.OKGREEN}[OK] OpenAI Agent initialized{Colors.ENDC}")
        except Exception as e:
            print(f"{Colors.FAIL}[✗] Error initializing OpenAI Agent: {e}{Colors.ENDC}")
            print(f"{Colors.WARNING}    Make sure OPENAI_API_KEY is set in environment{Colors.ENDC}")
            return None
        
        print(f"{Colors.OKGREEN}[OK] MORA system initialized successfully!{Colors.ENDC}")
        return openai_agent
        
    except FileNotFoundError as e:
        print(f"{Colors.FAIL}[✗] Error: Ontology not found!{Colors.ENDC}")
        print(f"{Colors.WARNING}    Expected location: {ONTOLOGY_PATH}{Colors.ENDC}")
        return None
    except Exception as e:
        print(f"{Colors.FAIL}[✗] Error initializing system: {e}{Colors.ENDC}")
        logger.exception("Initialization error")
        return None


def inspect_ontology():
    """Inspect the ontology."""
    print(f"\n{Colors.BOLD}Ontology Inspection:{Colors.ENDC}")
    
    try:
        from src.ontology.loader import OntologyLoader
        
        onto = OntologyLoader(str(ONTOLOGY_PATH))
        stats = onto.get_statistics()
        
        print(f"\n{Colors.OKGREEN}Ontology Statistics:{Colors.ENDC}")
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        print(f"\n{Colors.OKGREEN}Ontology Context:{Colors.ENDC}")
        print(onto.get_ontology_context())
        
    except Exception as e:
        print(f"{Colors.FAIL}Error inspecting ontology: {e}{Colors.ENDC}")


def process_query(query: str, openai_agent) -> bool:
    """
    Process a user query through the MORA system.
    
    Args:
        query: User query
        openai_agent: OpenAI agent instance
    
    Returns:
        True if successful, False otherwise
    """
    print(f"\n{Colors.OKCYAN}[*] Processing query...{Colors.ENDC}\n")
    
    try:
        result = run_mora_query(query, str(ONTOLOGY_PATH), openai_agent)
        
        # Display results
        print(f"{Colors.BOLD}Response:{Colors.ENDC}")
        print(f"{Colors.OKGREEN}{result['response']}{Colors.ENDC}")
        
        print(f"\n{Colors.BOLD}Confidence: {Colors.ENDC}{result['confidence']:.2%}")
        
        if result['citations']:
            print(f"\n{Colors.BOLD}Citations:{Colors.ENDC}")
            for citation in result['citations'][:5]:  # Show first 5
                print(f"  - {citation['label']}: {citation['iri']}")
        
        # Show NLU analysis
        if result['nlu_analysis']:
            print(f"\n{Colors.BOLD}NLU Analysis:{Colors.ENDC}")
            print(f"  Intent: {result['nlu_analysis'].get('intent')}")
            print(f"  Query Type: {result['nlu_analysis'].get('query_type')}")
            if result['nlu_analysis'].get('entities'):
                print(f"  Entities: {', '.join([e['value'] for e in result['nlu_analysis']['entities']])}")
        
        return True
        
    except Exception as e:
        print(f"{Colors.FAIL}[✗] Error processing query: {e}{Colors.ENDC}")
        logger.exception("Query processing error")
        return False


def test_flow(openai_agent):
    """Execute test flow with sample queries."""
    print(f"\n{Colors.BOLD}Running Test Flow...{Colors.ENDC}\n")
    
    test_queries = [
        "What are all patients in the system?",
        "Show me patients with active tuberculosis",
        "What are the types of TB?",
        "List available treatments",
        "What are the symptoms of TB?",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{Colors.BOLD}Test {i}/{len(test_queries)}: {query}{Colors.ENDC}")
        print("-" * 60)
        
        if not process_query(query, openai_agent):
            print(f"{Colors.WARNING}[!] Test {i} failed{Colors.ENDC}")
        
        print()


def main():
    """Main CLI loop."""
    print_banner()
    
    # Load system
    openai_agent = load_system()
    if not openai_agent:
        print(f"{Colors.FAIL}Failed to initialize MORA system{Colors.ENDC}")
        return
    
    print(f"\n{Colors.OKCYAN}Type 'help' for available commands{Colors.ENDC}\n")
    
    # Main loop
    while True:
        try:
            user_input = input(f"{Colors.OKBLUE}mora> {Colors.ENDC}").strip()
            
            if not user_input:
                continue
            
            # Parse command
            parts = user_input.split(maxsplit=1)
            command = parts[0].lower()
            args = parts[1] if len(parts) > 1 else ""
            
            if command in ["exit", "quit"]:
                print(f"{Colors.OKCYAN}Goodbye!{Colors.ENDC}")
                break
            
            elif command == "help":
                print_help()
            
            elif command == "inspect-onto":
                inspect_ontology()
            
            elif command == "test-flow":
                test_flow(openai_agent)
            
            elif command == "query":
                if not args:
                    print(f"{Colors.WARNING}[!] Please provide a query{Colors.ENDC}")
                else:
                    process_query(args, openai_agent)
            
            else:
                print(f"{Colors.WARNING}[!] Unknown command: {command}{Colors.ENDC}")
                print(f"{Colors.OKCYAN}Type 'help' for available commands{Colors.ENDC}")
        
        except KeyboardInterrupt:
            print(f"\n{Colors.OKCYAN}Goodbye!{Colors.ENDC}")
            break
        except Exception as e:
            print(f"{Colors.FAIL}Error: {e}{Colors.ENDC}")
            logger.exception("CLI error")


if __name__ == "__main__":
    main()
