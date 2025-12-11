"""
MORA Quick Individual Adder
Add multiple individuals quickly with a simple interface
"""

import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from src.ontology.loader import OntologyLoader


class IndividualAdder:
    """Helper class to add individuals to the ontology."""
    
    def __init__(self, ontology_path):
        self.onto_loader = OntologyLoader(str(ontology_path))
        self.onto = self.onto_loader.onto
        self.ontology_path = ontology_path
    
    def add_patient(self, name, age, gender, status="Active"):
        """Add a patient individual."""
        Patient = self.onto.Patient
        ind_name = f"Patient_{name.replace(' ', '_')}"
        
        patient = Patient(ind_name)
        
        # Set properties using the namespace
        ns = self.onto
        
        # Try different property names
        try:
            patient.patientName = [name]
        except:
            try:
                patient.name = [name]
            except:
                pass
        
        try:
            patient.patientAge = [float(age)]
        except:
            try:
                patient.age = [float(age)]
            except:
                pass
        
        try:
            patient.patientGender = [gender]
        except:
            try:
                patient.gender = [gender]
            except:
                pass
        
        try:
            patient.status = [status]
        except:
            pass
        
        print(f"✓ Added patient: {name} ({age} years, {gender})")
        return patient
    
    def add_symptom(self, name, severity="Moderate"):
        """Add a symptom individual."""
        try:
            Symptom = self.onto.Symptom
            ind_name = f"Symptom_{name.replace(' ', '_')}"
            
            symptom = Symptom(ind_name)
            
            try:
                symptom.symptomName = [name]
            except:
                pass
            
            try:
                symptom.severity = [severity]
            except:
                pass
            
            print(f"✓ Added symptom: {name}")
            return symptom
        except Exception as e:
            print(f"✗ Error adding symptom: {e}")
            return None
    
    def add_medication(self, name, dosage, frequency):
        """Add a medication individual."""
        try:
            # Try different class names
            Medication = None
            for cls in self.onto.classes():
                if 'Medication' in cls.name or 'Drug' in cls.name:
                    Medication = cls
                    break
            
            if not Medication:
                print("✗ Medication/Drug class not found")
                return None
            
            ind_name = f"{Medication.name}_{name.replace(' ', '_')}"
            med = Medication(ind_name)
            
            try:
                med.drugName = [name]
            except:
                try:
                    med.medicationName = [name]
                except:
                    pass
            
            try:
                med.drugDosage = [dosage]
            except:
                try:
                    med.dosage = [dosage]
                except:
                    pass
            
            try:
                med.frequency = [frequency]
            except:
                pass
            
            print(f"✓ Added medication: {name} ({dosage})")
            return med
        except Exception as e:
            print(f"✗ Error adding medication: {e}")
            return None
    
    def add_tb_case(self, patient, tb_type, status):
        """Add a TB case individual."""
        try:
            TuberculosisCases = None
            for cls in self.onto.classes():
                if 'Tuberculosis' in cls.name:
                    TuberculosisCases = cls
                    break
            
            if not TuberculosisCases:
                print("✗ Tuberculosis class not found")
                return None
            
            ind_name = f"TB_Case_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            tb_case = TuberculosisCases(ind_name)
            
            print(f"✓ Added TB case for patient: {patient.name}")
            return tb_case
        except Exception as e:
            print(f"✗ Error adding TB case: {e}")
            return None
    
    def save(self):
        """Save ontology to file."""
        try:
            self.onto.save(file=str(self.ontology_path))
            print(f"\n✓ Ontology saved successfully!")
            return True
        except Exception as e:
            print(f"\n✗ Error saving ontology: {e}")
            return False


def interactive_mode():
    """Interactive mode to add individuals."""
    print("\n" + "=" * 70)
    print("  MORA Ontology - Quick Individual Adder")
    print("=" * 70 + "\n")
    
    ontology_path = Path("data/ontology/Ontologia_MORA.rdf")
    
    try:
        adder = IndividualAdder(ontology_path)
        
        print("✓ Ontology loaded\n")
        
        while True:
            print("\nWhat would you like to add?")
            print("  1. Patient")
            print("  2. Symptom")
            print("  3. Medication")
            print("  4. TB Case")
            print("  5. View individuals")
            print("  6. Save and exit")
            print("  7. Exit (no save)")
            
            choice = input("\nChoice (1-7): ").strip()
            
            if choice == "1":
                print("\n--- Add Patient ---")
                name = input("Patient name: ").strip()
                if not name:
                    continue
                age = input("Age: ").strip()
                gender = input("Gender (M/F): ").strip()
                adder.add_patient(name, age, gender)
            
            elif choice == "2":
                print("\n--- Add Symptom ---")
                name = input("Symptom name: ").strip()
                if not name:
                    continue
                severity = input("Severity (Mild/Moderate/Severe): ").strip() or "Moderate"
                adder.add_symptom(name, severity)
            
            elif choice == "3":
                print("\n--- Add Medication ---")
                name = input("Medication name: ").strip()
                if not name:
                    continue
                dosage = input("Dosage (e.g., 300mg): ").strip()
                frequency = input("Frequency (e.g., daily): ").strip()
                adder.add_medication(name, dosage, frequency)
            
            elif choice == "4":
                print("\n--- Add TB Case ---")
                print("(Feature coming soon)")
            
            elif choice == "5":
                print("\n--- Current Individuals ---\n")
                for ind in adder.onto.individuals():
                    classes = [cls.name for cls in ind.is_a]
                    print(f"  {ind.name} ({', '.join(classes)})")
                print()
            
            elif choice == "6":
                if adder.save():
                    print("Goodbye!")
                    break
            
            elif choice == "7":
                print("Exiting without saving...")
                break
            
            else:
                print("Invalid choice")
    
    except Exception as e:
        print(f"Error: {e}")


def example_mode():
    """Add example individuals for testing."""
    print("\n" + "=" * 70)
    print("  MORA Ontology - Adding Examples")
    print("=" * 70 + "\n")
    
    ontology_path = Path("data/ontology/Ontologia_MORA.rdf")
    
    try:
        adder = IndividualAdder(ontology_path)
        
        print("Adding example individuals...\n")
        
        # Add patients
        adder.add_patient("João Silva", 42, "M", "Active")
        adder.add_patient("Maria Santos", 28, "F", "Active")
        adder.add_patient("Pedro Costa", 55, "M", "Recovered")
        
        # Add symptoms
        adder.add_symptom("Persistent Cough", "Severe")
        adder.add_symptom("Chest Pain", "Moderate")
        adder.add_symptom("Night Sweats", "Moderate")
        
        # Add medications
        adder.add_medication("Isoniazid", "300mg", "daily")
        adder.add_medication("Rifampicin", "600mg", "daily")
        adder.add_medication("Pyrazinamide", "25mg/kg", "daily")
        
        # Save
        if adder.save():
            print("\n✓ Examples added successfully!")
    
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "example":
        example_mode()
    else:
        interactive_mode()
