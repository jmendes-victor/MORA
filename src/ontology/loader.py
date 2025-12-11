"""
Ontology Loader and Manager for MORA using Owlready2
"""
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from owlready2 import get_ontology, World, Thing, ObjectProperty, DataProperty

logger = logging.getLogger(__name__)


def _serialize_value(value):
    """
    Convert non-JSON-serializable values to JSON-compatible format.
    
    Args:
        value: Value to serialize
    
    Returns:
        JSON-serializable version of the value
    """
    if value is None:
        return None
    elif isinstance(value, (date, datetime)):
        return value.isoformat()
    elif isinstance(value, (list, tuple)):
        return [_serialize_value(v) for v in value]
    elif isinstance(value, dict):
        return {k: _serialize_value(v) for k, v in value.items()}
    else:
        return value


class OntologyLoader:
    """Manager for loading and accessing MORA ontology."""
    
    def __init__(self, ontology_path: str):
        """
        Initialize ontology loader.
        
        Args:
            ontology_path: Path to ontology file (.rdf, .owl, etc)
        """
        self.ontology_path = Path(ontology_path)
        self.world = World()
        self.onto = None
        self.reasoner_active = False
        
        # Load ontology
        self.load_ontology()
    
    def load_ontology(self) -> None:
        """Load ontology from file."""
        try:
            # Load ontology
            self.onto = self.world.get_ontology(f"file://{self.ontology_path.absolute()}").load()
            
            logger.info(f"[OK] Ontology loaded: {self.ontology_path}")
            
            # Statistics
            classes = list(self.onto.classes())
            properties = list(self.onto.properties())
            individuals = list(self.onto.individuals())
            
            logger.info(f"  - Classes: {len(classes)}")
            logger.info(f"  - Properties: {len(properties)}")
            logger.info(f"  - Individuals: {len(individuals)}")
            
        except Exception as e:
            logger.error(f"[ERROR] Failed to load ontology: {e}")
            raise
    
    def activate_reasoner(self):
        """
        Activate DL reasoning with Owlready2 using Pellet/HermiT.
        Handles inheritance cycle errors gracefully.
        """
        self.reasoner_active = False
        
        try:
            from owlready2 import sync_reasoner_pellet
            
            logger.info("[Reasoner] Starting Pellet synchronization...")
            
            # Use infer_property_values to materialize inferences
            with self.onto:
                sync_reasoner_pellet(
                    infer_property_values=True,
                    infer_data_property_values=True,
                    debug=0
                )
            
            self.reasoner_active = True
            logger.info("[Reasoner] ✓ Pellet synchronized successfully!")
            logger.info("[Reasoner] Individuals automatically classified")
            
        except Exception as e:
            error_msg = str(e)
            
            # Inheritance cycle error is common but not critical
            if "inheritance cycle" in error_msg.lower():
                logger.warning(f"[Reasoner] Pellet detected inheritance cycle (non-critical)")
                logger.info("[Reasoner] Partial inferences may be available")
                self.reasoner_active = True  # Partial inferences available
            else:
                logger.warning(f"[Reasoner] Pellet failed: {e}")
                logger.info("[Reasoner] Trying with HermiT...")
                
                try:
                    from owlready2 import sync_reasoner
                    
                    with self.onto:
                        sync_reasoner(infer_property_values=True)
                    
                    self.reasoner_active = True
                    logger.info("[Reasoner] ✓ HermiT executed successfully!")
                    
                except Exception as e2:
                    logger.error(f"[Reasoner] Both reasoners failed: {e2}")
                    logger.info("[Reasoner] Continuing with direct analysis (no automatic inferences)")
                    self.reasoner_active = False
    
    def get_ontology_context(self) -> str:
        """
        Get a text description of ontology structure for LLM context.
        
        Returns:
            String describing classes, properties, and structure
        """
        try:
            classes = list(self.onto.classes())
            properties = list(self.onto.properties())
            
            context = "MORA Ontology Structure:\n\n"
            
            # Classes
            context += "Classes:\n"
            for cls in classes[:20]:  # Limit to first 20
                context += f"  - {cls.name}\n"
            if len(classes) > 20:
                context += f"  ... and {len(classes) - 20} more classes\n"
            
            # Properties
            context += "\nProperties:\n"
            for prop in properties[:15]:  # Limit to first 15
                context += f"  - {prop.name}\n"
            if len(properties) > 15:
                context += f"  ... and {len(properties) - 15} more properties\n"
            
            return context
        except Exception as e:
            logger.error(f"Error getting ontology context: {e}")
            return "Ontology context unavailable"
    
    def query_class_instances(self, class_name: str) -> List[Dict[str, Any]]:
        """
        Query all instances of a specific class.
        
        Args:
            class_name: Name of the class
        
        Returns:
            List of instances with their properties
        """
        try:
            cls = getattr(self.onto, class_name, None)
            if not cls:
                logger.warning(f"Class '{class_name}' not found")
                return []
            
            instances = []
            for instance in cls.instances():
                info = self._extract_instance_info(instance)
                instances.append(info)
            
            logger.info(f"Found {len(instances)} instances of {class_name}")
            return instances
            
        except Exception as e:
            logger.error(f"Error querying class instances: {e}")
            return []
    
    def _extract_instance_info(self, instance) -> Dict[str, Any]:
        """
        Extract information from an ontology instance.
        
        Args:
            instance: Ontology instance
        
        Returns:
            Dictionary with instance information
        """
        info = {
            "id": instance.name,
            "iri": str(instance.iri),
            "types": [str(t.name) if hasattr(t, 'name') else str(t) for t in instance.is_a]
        }
        
        # Extract data properties
        for prop in self.onto.data_properties():
            try:
                value = getattr(instance, prop.name, None)
                if value:
                    serialized = _serialize_value(value) if not isinstance(value, list) else _serialize_value(list(value))
                    info[prop.name] = serialized
            except:
                pass
        
        # Extract object properties
        for prop in self.onto.object_properties():
            try:
                value = getattr(instance, prop.name, None)
                if value:
                    if isinstance(value, list):
                        info[prop.name] = [v.name if hasattr(v, 'name') else str(v) for v in value]
                    else:
                        info[prop.name] = value.name if hasattr(value, 'name') else str(value)
            except:
                pass
        
        return info
    
    def search_by_property(self, property_name: str, value: Any) -> List[Dict[str, Any]]:
        """
        Search instances by property value.
        
        Args:
            property_name: Name of property to search
            value: Value to search for
        
        Returns:
            List of matching instances
        """
        try:
            results = []
            
            for individual in self.onto.individuals():
                try:
                    prop_value = getattr(individual, property_name, None)
                    if prop_value:
                        if isinstance(prop_value, list):
                            if value in prop_value or str(value) in [str(v) for v in prop_value]:
                                results.append(self._extract_instance_info(individual))
                        elif str(prop_value) == str(value):
                            results.append(self._extract_instance_info(individual))
                except:
                    pass
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching by property: {e}")
            return []
    
    def get_class_hierarchy(self, class_name: str) -> Dict[str, Any]:
        """
        Get class hierarchy (parents and children).
        
        Args:
            class_name: Name of class
        
        Returns:
            Dictionary with hierarchy information
        """
        try:
            cls = getattr(self.onto, class_name, None)
            if not cls:
                return {}
            
            hierarchy = {
                "name": class_name,
                "iri": str(cls.iri),
                "parents": [p.name for p in cls.is_a if hasattr(p, 'name')],
                "children": [c.name for c in self.onto.classes() if cls in c.is_a]
            }
            
            return hierarchy
            
        except Exception as e:
            logger.error(f"Error getting class hierarchy: {e}")
            return {}
    
    def get_statistics(self) -> Dict[str, int]:
        """
        Get ontology statistics.
        
        Returns:
            Dictionary with counts
        """
        try:
            return {
                "classes": len(list(self.onto.classes())),
                "properties": len(list(self.onto.properties())),
                "individuals": len(list(self.onto.individuals())),
                "data_properties": len(list(self.onto.data_properties())),
                "object_properties": len(list(self.onto.object_properties())),
            }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
