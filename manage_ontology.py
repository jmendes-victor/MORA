"""
MORA Ontology Individual Manager
Add individuals to the MORA ontology easily
"""

import sys
from pathlib import Path

# Setup paths
sys.path.insert(0, str(Path(__file__).parent))

from src.ontology.loader import OntologyLoader


def main():
    print("\n" + "=" * 70)
    print("  MORA Ontology - Individual Manager")
    print("  Add, view, and manage individuals in the ontology")
    print("=" * 70 + "\n")
    
    ontology_path = Path("data/ontology/Ontologia_MORA.rdf")
    
    if not ontology_path.exists():
        print(f"❌ Ontology file not found: {ontology_path}")
        return
    
    try:
        # Load ontology
        onto = OntologyLoader(str(ontology_path))
        print("✓ Ontology loaded successfully\n")
        
        # Show available classes
        print("Available classes in the ontology:")
        classes = list(onto.onto.classes())
        for i, cls in enumerate(classes, 1):
            count = len(list(cls.instances()))
            print(f"  {i}. {cls.name} ({count} instances)")
        
        print("\n" + "-" * 70)
        print("Commands:")
        print("  add     - Add a new individual")
        print("  list    - List individuals by class")
        print("  show    - Show individual details")
        print("  delete  - Delete an individual")
        print("  export  - Export ontology (save)")
        print("  help    - Show this help")
        print("  exit    - Exit")
        print("-" * 70 + "\n")
        
        # Main loop
        while True:
            try:
                cmd = input("mora-ontology> ").strip().lower()
                
                if not cmd:
                    continue
                
                if cmd == "exit":
                    print("Goodbye!")
                    break
                
                elif cmd == "help":
                    print("\nAvailable commands:")
                    print("  add     - Add a new individual to a class")
                    print("  list    - List all individuals by class")
                    print("  show    - Show details of an individual")
                    print("  delete  - Delete an individual")
                    print("  export  - Save changes to the ontology file")
                    print("  exit    - Exit the program\n")
                
                elif cmd == "add":
                    add_individual(onto)
                
                elif cmd == "list":
                    list_individuals(onto)
                
                elif cmd == "show":
                    show_individual(onto)
                
                elif cmd == "delete":
                    delete_individual(onto)
                
                elif cmd == "export":
                    export_ontology(onto, str(ontology_path))
                
                else:
                    print(f"Unknown command: {cmd}")
                    print("Type 'help' for available commands")
            
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")
    
    except Exception as e:
        print(f"❌ Error loading ontology: {e}")


def add_individual(onto):
    """Add a new individual to the ontology."""
    print("\n--- Add Individual ---")
    
    # Show classes
    classes = list(onto.onto.classes())
    print("\nSelect a class:")
    for i, cls in enumerate(classes, 1):
        print(f"  {i}. {cls.name}")
    
    try:
        choice = int(input("\nClass number: "))
        if 1 <= choice <= len(classes):
            cls = classes[choice - 1]
        else:
            print("Invalid choice")
            return
    except ValueError:
        print("Invalid input")
        return
    
    # Get individual name
    name = input(f"\nIndividual name (will be: {cls.name}_{{}})): ").strip()
    if not name:
        print("Name cannot be empty")
        return
    
    individual_name = f"{cls.name}_{name}"
    
    # Create individual
    try:
        ind = onto.onto[individual_name]
        if ind is None:
            # Create new individual
            ind = cls(individual_name)
            print(f"✓ Individual '{individual_name}' created")
            
            # Ask for properties
            add_properties(onto, ind, cls)
        else:
            print(f"Individual '{individual_name}' already exists")
    
    except Exception as e:
        print(f"Error creating individual: {e}")


def add_properties(onto, individual, cls):
    """Add properties to an individual."""
    print(f"\nAdding properties to {individual.name}:")
    
    # Get data properties for this class
    data_props = []
    for prop in onto.onto.data_properties():
        if cls in prop.domain:
            data_props.append(prop)
    
    if data_props:
        print("\nAvailable data properties:")
        for i, prop in enumerate(data_props, 1):
            print(f"  {i}. {prop.name}")
        
        for prop in data_props:
            value = input(f"\n{prop.name}: ").strip()
            if value:
                try:
                    setattr(individual, prop, [value])
                    print(f"  ✓ Set {prop.name} = {value}")
                except Exception as e:
                    print(f"  Error: {e}")
    
    print("\n✓ Individual properties saved\n")


def list_individuals(onto):
    """List all individuals by class."""
    print("\n--- Individuals by Class ---\n")
    
    classes = list(onto.onto.classes())
    has_individuals = False
    
    for cls in classes:
        individuals = list(cls.instances())
        if individuals:
            has_individuals = True
            print(f"{cls.name} ({len(individuals)}):")
            for ind in individuals:
                print(f"  - {ind.name}")
            print()
    
    if not has_individuals:
        print("No individuals found in the ontology.")
    
    print()


def show_individual(onto):
    """Show details of an individual."""
    print("\n--- Show Individual ---")
    
    # Get all individuals
    all_individuals = list(onto.onto.individuals())
    
    if not all_individuals:
        print("No individuals found")
        return
    
    print("\nAvailable individuals:")
    for i, ind in enumerate(all_individuals, 1):
        print(f"  {i}. {ind.name}")
    
    try:
        choice = int(input("\nIndividual number: "))
        if 1 <= choice <= len(all_individuals):
            ind = all_individuals[choice - 1]
        else:
            print("Invalid choice")
            return
    except ValueError:
        print("Invalid input")
        return
    
    # Show details
    print(f"\n--- {ind.name} ---")
    print(f"Type: {[cls.name for cls in ind.is_a]}")
    
    # Show properties
    has_properties = False
    
    # Data properties
    for prop in onto.onto.data_properties():
        values = getattr(ind, prop.name, [])
        if values:
            has_properties = True
            print(f"  {prop.name}: {values}")
    
    # Object properties
    for prop in onto.onto.object_properties():
        values = getattr(ind, prop.name, [])
        if values:
            has_properties = True
            print(f"  {prop.name}: {[v.name for v in values]}")
    
    if not has_properties:
        print("  (no properties)")
    
    print()


def delete_individual(onto):
    """Delete an individual from the ontology."""
    print("\n--- Delete Individual ---")
    
    # Get all individuals
    all_individuals = list(onto.onto.individuals())
    
    if not all_individuals:
        print("No individuals found")
        return
    
    print("\nAvailable individuals:")
    for i, ind in enumerate(all_individuals, 1):
        print(f"  {i}. {ind.name}")
    
    try:
        choice = int(input("\nIndividual number: "))
        if 1 <= choice <= len(all_individuals):
            ind = all_individuals[choice - 1]
        else:
            print("Invalid choice")
            return
    except ValueError:
        print("Invalid input")
        return
    
    # Confirm
    confirm = input(f"\nDelete '{ind.name}'? (y/n): ").strip().lower()
    if confirm == 'y':
        try:
            name = ind.name
            onto.onto.remove(ind)
            print(f"✓ Individual '{name}' deleted\n")
        except Exception as e:
            print(f"Error: {e}\n")
    else:
        print("Cancelled\n")


def export_ontology(onto, path):
    """Export/save ontology to file."""
    print("\n--- Export Ontology ---")
    
    try:
        onto.onto.save(file=path)
        print(f"✓ Ontology saved to {path}\n")
    except Exception as e:
        print(f"Error saving ontology: {e}\n")


if __name__ == "__main__":
    main()
