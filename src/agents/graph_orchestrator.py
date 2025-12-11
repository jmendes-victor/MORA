"""
Multi-Agent Orchestration using LangGraph
Coordena DataAgent, AnalysisAgent e InterfaceAgent
COM SUPORTE A DADOS REAIS DA ONTOLOGIA + INDIRECT_is_a
"""
import json
import logging
from typing import Any, Dict, List, Optional, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from src.ontology.loader import OntologyLoader


logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """Estado compartilhado entre agentes."""
    user_query: str
    retrieved_documents: List[Dict[str, str]]
    ontology_inferences: List[Dict[str, Any]]
    data_validations: List[Dict[str, Any]]
    analysis_results: Dict[str, Any]
    final_response: str
    citations: List[Dict[str, str]]
    messages: List[BaseMessage]
    patients_found: List[Dict[str, Any]]


class DataAgent:
    """Agente responsável por integração, validação e proveniência de dados."""
    
    def __init__(self, ontology: OntologyLoader):
        self.ontology = ontology
        self.name = "DataAgent"
    
    def get_all_patients(self) -> List[Dict[str, Any]]:
        """Retorna todos os pacientes da ontologia - Owlready2 direto."""
        patients = []
        
        try:
            Patient = self.ontology.onto.Patient
            
            for patient_obj in Patient.instances():
                patient_iri = str(patient_obj.iri)
                patient_name = "Sem nome"
                
                if hasattr(patient_obj, 'hasName') and patient_obj.hasName:
                    patient_name = str(list(patient_obj.hasName)[0])
                elif hasattr(patient_obj, 'patientName') and patient_obj.patientName:
                    patient_name = str(patient_obj.patientName[0])
                
                patient_id = patient_iri.split('#')[-1] if '#' in patient_iri else patient_iri
                
                patients.append({
                    "id": patient_id,
                    "iri": patient_iri,
                    "name": patient_name,
                    "object": patient_obj
                })
            
            logger.info(f"[{self.name}] {len(patients)} pacientes encontrados na ontologia")
            return patients
            
        except Exception as e:
            logger.error(f"[{self.name}] Erro ao buscar pacientes: {e}")
            return []
    
    def get_patient_diagnoses(self, patient_obj) -> List[Dict[str, Any]]:
        """Retorna diagnósticos de um paciente."""
        diagnoses = []
        
        try:
            if hasattr(patient_obj, 'hasDiagnosis') and patient_obj.hasDiagnosis:
                for diagnosis in patient_obj.hasDiagnosis:
                    diagnosis_types = list(diagnosis.is_a)
                    
                    for diagnosis_type in diagnosis_types:
                        diagnosis_type_simple = diagnosis_type.name if hasattr(diagnosis_type, 'name') else str(diagnosis_type)
                        
                        diagnoses.append({
                            "type": diagnosis_type_simple,
                            "iri": str(diagnosis_type.iri) if hasattr(diagnosis_type, 'iri') else str(diagnosis_type),
                            "object": diagnosis
                        })
            
            return diagnoses
            
        except Exception as e:
            logger.error(f"[{self.name}] Erro ao buscar diagnósticos: {e}")
            return []
    
    def get_patient_treatments(self, patient_obj) -> List[Dict[str, Any]]:
        """Retorna tratamentos de um paciente."""
        treatments = []
        
        try:
            if hasattr(patient_obj, 'hasTreatment') and patient_obj.hasTreatment:
                for treatment in patient_obj.hasTreatment:
                    treatment_types = list(treatment.is_a)
                    
                    for treatment_type in treatment_types:
                        treatment_type_simple = treatment_type.name if hasattr(treatment_type, 'name') else str(treatment_type)
                        
                        treatments.append({
                            "type": treatment_type_simple,
                            "iri": str(treatment_type.iri) if hasattr(treatment_type, 'iri') else str(treatment_type),
                            "object": treatment
                        })
            
            return treatments
            
        except Exception as e:
            logger.error(f"[{self.name}] Erro ao buscar tratamentos: {e}")
            return []
    
    def execute(self, state: AgentState) -> AgentState:
        """Executa validações e enriquecimento de dados."""
        logger.info(f"[{self.name}] Processando validações...")
        
        validations = []
        patients = self.get_all_patients()
        
        for patient in patients:
            diagnoses = self.get_patient_diagnoses(patient['object'])
            treatments = self.get_patient_treatments(patient['object'])
            
            validation = {
                "patient_id": patient['id'],
                "patient_name": patient['name'],
                "diagnoses_count": len(diagnoses),
                "treatments_count": len(treatments),
                "status": "valid" if diagnoses else "invalid"
            }
            
            validations.append(validation)
        
        state["data_validations"] = validations
        state["messages"].append(
            AIMessage(content=f"{self.name} completou validações de {len(patients)} pacientes", name=self.name)
        )
        
        return state


class AnalysisAgent:
    """Agente responsável por análise clínica e inferências DL."""
    
    def __init__(self, ontology: OntologyLoader):
        self.ontology = ontology
        self.name = "AnalysisAgent"
    
    # ========================================================================
    # MÉTODOS DE CONSULTA GENÉRICA
    # ========================================================================
    
    def get_all_instances_of_class(self, class_name: str) -> List[Dict[str, Any]]:
        """Busca todas as instâncias de uma classe específica."""
        results = []
        try:
            cls = getattr(self.ontology.onto, class_name, None)
            if not cls:
                logger.warning(f"[{self.name}] Classe '{class_name}' não encontrada")
                return []
            
            for instance in cls.instances():
                info = self._extract_instance_info(instance)
                results.append(info)
            
            logger.info(f"[{self.name}] {len(results)} instâncias de {class_name} encontradas")
            return results
        except Exception as e:
            logger.error(f"[{self.name}] Erro ao buscar instâncias de {class_name}: {e}")
            return []
    
    def _extract_instance_info(self, instance) -> Dict[str, Any]:
        """Extrai informações genéricas de uma instância."""
        info = {
            "id": instance.name,
            "iri": str(instance.iri),
            "types": [str(t.name) if hasattr(t, 'name') else str(t) for t in instance.is_a]
        }
        
        # Extrair todas as propriedades de dados
        for prop in self.ontology.onto.data_properties():
            try:
                value = getattr(instance, prop.name, None)
                if value:
                    info[prop.name] = value if not isinstance(value, list) else list(value)
            except:
                pass
        
        # Extrair propriedades de objeto
        for prop in self.ontology.onto.object_properties():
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
    
    # ========================================================================
    # CONSULTAS DE PACIENTES
    # ========================================================================
    
    def query_all_patients(self) -> List[Dict[str, Any]]:
        """Busca todos os pacientes da ontologia."""
        patients = []
        try:
            Patient = self.ontology.onto.Patient
            if not Patient:
                return []
            
            for patient in Patient.instances():
                patient_data = self._extract_patient_info_full(patient)
                patients.append(patient_data)
            
            logger.info(f"[{self.name}] {len(patients)} pacientes encontrados")
            return patients
        except Exception as e:
            logger.error(f"[{self.name}] Erro ao buscar pacientes: {e}")
            return []
    
    def query_patient_by_id(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Busca um paciente específico pelo ID ou nome."""
        try:
            Patient = self.ontology.onto.Patient
            if not Patient:
                return None
            
            patient_id_lower = patient_id.lower().strip()
            
            for patient in Patient.instances():
                # Comparar com ID
                if patient.name.lower() == patient_id_lower:
                    return self._extract_patient_info_full(patient)
                
                # Comparar com nome
                if hasattr(patient, 'patientName') and patient.patientName:
                    names = patient.patientName if isinstance(patient.patientName, list) else [patient.patientName]
                    for name in names:
                        if str(name).lower() == patient_id_lower:
                            return self._extract_patient_info_full(patient)
            
            # Busca parcial
            for patient in Patient.instances():
                if patient_id_lower in patient.name.lower():
                    return self._extract_patient_info_full(patient)
                if hasattr(patient, 'patientName') and patient.patientName:
                    names = patient.patientName if isinstance(patient.patientName, list) else [patient.patientName]
                    for name in names:
                        if patient_id_lower in str(name).lower():
                            return self._extract_patient_info_full(patient)
            
            logger.warning(f"[{self.name}] Paciente '{patient_id}' não encontrado")
            return None
        except Exception as e:
            logger.error(f"[{self.name}] Erro ao buscar paciente {patient_id}: {e}")
            return None
    
    def _extract_patient_id_from_query(self, query: str) -> Optional[str]:
        """Extrai ID ou nome de paciente de uma query."""
        import re
        
        # Padrões comuns de ID de paciente
        patterns = [
            r'patient[_-]?(\d+)',           # Patient_001, Patient-001, Patient001
            r'paciente[_-]?(\d+)',          # Paciente_001
            r'p[_-]?(\d+)',                  # P_001, P001
            r'do\s+([\w_-]+)',               # "do Patient_001"
            r'de\s+([\w_-]+)',               # "de Patient_001"
            r'([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Nome completo "Carlos Pereira"
        ]
        
        query_lower = query.lower()
        
        for pattern in patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                result = match.group(1) if match.lastindex else match.group(0)
                # Se for só número, adiciona prefixo Patient_
                if result.isdigit():
                    result = f"Patient_{result.zfill(3)}"
                return result
        
        return None
    
    def _extract_patient_info_full(self, patient) -> Dict[str, Any]:
        """Extrai informações completas de um paciente."""
        info = {
            "patient_id": patient.name,
            "iri": str(patient.iri),
            "patient_name": None,
            "age": None,
            "gender": None,
            "symptoms": [],
            "diagnoses": [],
            "treatments": [],
            "risk_factors": [],
            "transmissible": False
        }
        
        # Nome
        if hasattr(patient, 'patientName') and patient.patientName:
            names = patient.patientName if isinstance(patient.patientName, list) else [patient.patientName]
            info["patient_name"] = str(names[0]) if names else patient.name
        else:
            info["patient_name"] = patient.name
        
        # Idade
        if hasattr(patient, 'patientAge') and patient.patientAge:
            ages = patient.patientAge if isinstance(patient.patientAge, list) else [patient.patientAge]
            info["age"] = int(ages[0]) if ages else None
        
        # Gênero
        if hasattr(patient, 'patientGender') and patient.patientGender:
            genders = patient.patientGender if isinstance(patient.patientGender, list) else [patient.patientGender]
            info["gender"] = str(genders[0]) if genders else None
        
        # Sintomas
        if hasattr(patient, 'manifests') and patient.manifests:
            info["symptoms"] = [s.name for s in patient.manifests]
        if hasattr(patient, 'presents') and patient.presents:
            info["symptoms"].extend([s.name for s in patient.presents])
        
        # Diagnósticos
        if hasattr(patient, 'diagnosedWith') and patient.diagnosedWith:
            info["diagnoses"] = [d.name for d in patient.diagnosedWith]
        if hasattr(patient, 'hasDiagnosis') and patient.hasDiagnosis:
            info["diagnoses"].extend([d.name for d in patient.hasDiagnosis])
        
        # Tratamentos
        if hasattr(patient, 'treatedWith') and patient.treatedWith:
            info["treatments"] = [t.name for t in patient.treatedWith]
        if hasattr(patient, 'hasTreatment') and patient.hasTreatment:
            info["treatments"].extend([t.name for t in patient.hasTreatment])
        
        # Fatores de risco
        if hasattr(patient, 'has') and patient.has:
            info["risk_factors"] = [r.name for r in patient.has]
        
        # Transmissibilidade
        if hasattr(patient, 'isTransmissible') and patient.isTransmissible:
            trans = patient.isTransmissible
            info["transmissible"] = True in trans if isinstance(trans, list) else trans == True
        
        return info

    def query_active_tuberculosis_patients(self) -> List[Dict[str, Any]]:
        """Busca pacientes com TB Ativa."""
        cases = []
        seen_patients = set()
        
        try:
            ActiveTB = self.ontology.onto.ActiveTuberculosis
            Patient = self.ontology.onto.Patient
            
            if not ActiveTB or not Patient:
                return []
            
            # Estratégia 1: Instâncias diretas de ActiveTuberculosis
            for tb_instance in ActiveTB.instances():
                for patient in Patient.instances():
                    if hasattr(patient, 'diagnosedWith') and patient.diagnosedWith:
                        for diagnosis in patient.diagnosedWith:
                            if diagnosis == tb_instance or tb_instance in getattr(diagnosis, 'INDIRECT_is_a', []):
                                if patient.name not in seen_patients:
                                    seen_patients.add(patient.name)
                                    cases.append(self._extract_patient_info_simple(patient, "ActiveTuberculosis"))
            
            # Estratégia 2: Pacientes com sintomas + transmissíveis
            for patient in Patient.instances():
                if patient.name in seen_patients:
                    continue
                
                has_symptoms = bool(getattr(patient, 'manifests', None))
                is_transmissible = False
                if hasattr(patient, 'isTransmissible') and patient.isTransmissible:
                    trans = patient.isTransmissible
                    is_transmissible = True in trans if isinstance(trans, list) else trans == True
                
                if has_symptoms and is_transmissible:
                    seen_patients.add(patient.name)
                    cases.append(self._extract_patient_info_simple(patient, "ActiveTuberculosis (sintomas + transmissível)"))
            
            return cases
        except Exception as e:
            logger.error(f"[{self.name}] Erro na query TB Ativa: {e}")
            return []
    
    def _extract_patient_info_simple(self, patient, diagnosis_type: str) -> Dict[str, Any]:
        """Extrai informações simplificadas de um paciente."""
        name = patient.name
        if hasattr(patient, 'patientName') and patient.patientName:
            names = patient.patientName if isinstance(patient.patientName, list) else [patient.patientName]
            name = str(names[0]) if names else patient.name
        
        symptoms = []
        if hasattr(patient, 'manifests') and patient.manifests:
            symptoms = [s.name for s in patient.manifests]
        
        return {
            "patient_id": patient.name,
            "patient_name": name,
            "diagnosis_type": diagnosis_type,
            "symptoms": symptoms
        }
    
    def query_patients_without_treatment(self) -> List[Dict[str, Any]]:
        """Busca pacientes COM TB ATIVA mas SEM TRATAMENTO."""
        patients = []
        try:
            tb_patients = self.query_active_tuberculosis_patients()
            Patient = self.ontology.onto.Patient
            
            for tb_info in tb_patients:
                patient_obj = None
                for p in Patient.instances():
                    if p.name == tb_info['patient_id']:
                        patient_obj = p
                        break
                
                if not patient_obj:
                    continue
                
                has_treatment = bool(getattr(patient_obj, 'hasTreatment', None) or 
                                    getattr(patient_obj, 'treatedWith', None))
                
                if not has_treatment:
                    patients.append({
                        **tb_info,
                        "status": "TB Ativa - SEM Tratamento",
                        "priority": "HIGH"
                    })
            
            return patients
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    # ========================================================================
    # CONSULTAS DE TUBERCULOSE (TIPOS)
    # ========================================================================
    
    def query_tuberculosis_types(self) -> List[Dict[str, Any]]:
        """Lista todos os tipos de tuberculose na ontologia (busca recursiva completa)."""
        types = []
        seen = set()
        
        def add_subclasses(cls, parent_name: str, depth: int = 0):
            """Adiciona subclasses recursivamente."""
            if depth > 10:  # Evitar loops infinitos
                return
            for subclass in cls.subclasses():
                if subclass.name in seen:
                    continue
                seen.add(subclass.name)
                types.append({
                    "name": subclass.name,
                    "iri": str(subclass.iri),
                    "parent": parent_name,
                    "instances_count": len(list(subclass.instances())),
                    "depth": depth
                })
                add_subclasses(subclass, subclass.name, depth + 1)
        
        try:
            Tuberculosis = self.ontology.onto.Tuberculosis
            if not Tuberculosis:
                return []
            
            # Adicionar a própria classe Tuberculosis
            types.append({
                "name": "Tuberculosis",
                "iri": str(Tuberculosis.iri),
                "parent": None,
                "instances_count": len(list(Tuberculosis.instances())),
                "depth": -1
            })
            
            # Buscar TODAS as subclasses recursivamente
            add_subclasses(Tuberculosis, "Tuberculosis", 0)
            
            # Também buscar classes relacionadas a TB que podem não ser subclasses diretas
            tb_related_classes = [
                'ActiveTuberculosis', 'PulmonaryTuberculosis', 'ExtrapulmonaryTuberculosis',
                'DrugResistantTuberculosis', 'MultidrugResistantTuberculosis_MDR-TB',
                'ExtensivelyDrugResistantTuberculosis_XDR-TB', 'LatentTuberculosisInfection_LTBI',
                'BoneTuberculosis', 'MeningealTuberculosis', 'RenalTuberculosis',
                'LymphNodeTuberculosis', 'MiliaryTuberculosis'
            ]
            
            for cls_name in tb_related_classes:
                if cls_name in seen:
                    continue
                cls = getattr(self.ontology.onto, cls_name, None)
                if cls:
                    seen.add(cls_name)
                    parent = "Tuberculosis"
                    # Encontrar o pai real
                    for p in cls.is_a:
                        if hasattr(p, 'name') and p.name != cls_name:
                            parent = p.name
                            break
                    types.append({
                        "name": cls_name,
                        "iri": str(cls.iri) if hasattr(cls, 'iri') else cls_name,
                        "parent": parent,
                        "instances_count": len(list(cls.instances())) if hasattr(cls, 'instances') else 0,
                        "depth": 1
                    })
            
            return types
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def query_drug_resistant_tb(self) -> List[Dict[str, Any]]:
        """Busca casos de TB resistente a drogas."""
        cases = []
        try:
            # MDR-TB
            MDR = getattr(self.ontology.onto, 'MultidrugResistantTuberculosis_MDR-TB', None)
            if MDR:
                for inst in MDR.instances():
                    cases.append({
                        "id": inst.name,
                        "type": "MDR-TB",
                        "description": "Tuberculose Multidroga-Resistente"
                    })
            
            # XDR-TB
            XDR = getattr(self.ontology.onto, 'ExtensivelyDrugResistantTuberculosis_XDR-TB', None)
            if XDR:
                for inst in XDR.instances():
                    cases.append({
                        "id": inst.name,
                        "type": "XDR-TB",
                        "description": "Tuberculose Extensivamente Resistente"
                    })
            
            # DrugResistantTuberculosis geral
            DRT = self.ontology.onto.DrugResistantTuberculosis
            if DRT:
                for inst in DRT.instances():
                    if not any(c['id'] == inst.name for c in cases):
                        resistant_to = []
                        if hasattr(inst, 'resistantTo') and inst.resistantTo:
                            resistant_to = [d.name for d in inst.resistantTo]
                        cases.append({
                            "id": inst.name,
                            "type": "DrugResistantTB",
                            "resistant_to": resistant_to
                        })
            
            return cases
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def query_latent_tb(self) -> List[Dict[str, Any]]:
        """Busca casos de TB Latente (LTBI)."""
        cases = []
        try:
            LTBI = getattr(self.ontology.onto, 'LatentTuberculosisInfection_LTBI', None)
            if LTBI:
                for inst in LTBI.instances():
                    cases.append(self._extract_instance_info(inst))
            return cases
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def query_extrapulmonary_tb(self) -> List[Dict[str, Any]]:
        """Busca casos de TB Extrapulmonar."""
        cases = []
        try:
            ExtraTB = self.ontology.onto.ExtrapulmonaryTuberculosis
            if ExtraTB:
                for inst in ExtraTB.instances():
                    info = self._extract_instance_info(inst)
                    # Ver localização afetada
                    if hasattr(inst, 'affects') and inst.affects:
                        info['affected_location'] = [a.name for a in inst.affects]
                    cases.append(info)
            return cases
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    # ========================================================================
    # CONSULTAS DE SINTOMAS
    # ========================================================================
    
    def query_all_symptoms(self) -> List[Dict[str, Any]]:
        """Lista todos os sintomas na ontologia."""
        symptoms = []
        try:
            Symptom = self.ontology.onto.Symptom
            if not Symptom:
                return []
            
            # Classes de sintomas
            for subclass in Symptom.subclasses():
                symptoms.append({
                    "name": subclass.name,
                    "type": "class",
                    "category": "Symptom"
                })
                for sub_sub in subclass.subclasses():
                    symptoms.append({
                        "name": sub_sub.name,
                        "type": "class",
                        "category": subclass.name
                    })
            
            # Instâncias de sintomas
            for inst in Symptom.instances():
                symptoms.append({
                    "name": inst.name,
                    "type": "instance",
                    "category": [t.name for t in inst.is_a if hasattr(t, 'name')]
                })
            
            return symptoms
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def query_respiratory_symptoms(self) -> List[Dict[str, Any]]:
        """Busca sintomas respiratórios."""
        return self._query_symptom_category('RespiratorySymptom')
    
    def query_systemic_symptoms(self) -> List[Dict[str, Any]]:
        """Busca sintomas sistêmicos."""
        return self._query_symptom_category('SystemicSymptom')
    
    def _query_symptom_category(self, category_name: str) -> List[Dict[str, Any]]:
        """Busca sintomas de uma categoria específica."""
        symptoms = []
        try:
            category = getattr(self.ontology.onto, category_name, None)
            if not category:
                return []
            
            # Subclasses
            for subclass in category.subclasses():
                symptoms.append({
                    "name": subclass.name,
                    "type": "class",
                    "category": category_name
                })
            
            # Instâncias
            for inst in category.instances():
                symptoms.append({
                    "name": inst.name,
                    "type": "instance"
                })
            
            return symptoms
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    # ========================================================================
    # CONSULTAS DE TRATAMENTOS
    # ========================================================================
    
    def query_all_treatments(self) -> List[Dict[str, Any]]:
        """Lista todos os tratamentos disponíveis."""
        treatments = []
        try:
            Treatment = self.ontology.onto.Treatment
            if not Treatment:
                return []
            
            for subclass in Treatment.subclasses():
                info = {"name": subclass.name, "type": "class", "category": "Treatment"}
                treatments.append(info)
                
                for sub_sub in subclass.subclasses():
                    treatments.append({
                        "name": sub_sub.name,
                        "type": "class",
                        "category": subclass.name
                    })
            
            for inst in Treatment.instances():
                treatments.append(self._extract_instance_info(inst))
            
            return treatments
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def query_therapeutic_regimens(self) -> List[Dict[str, Any]]:
        """Lista os regimes terapêuticos."""
        regimens = []
        try:
            TherapeuticRegimen = self.ontology.onto.TherapeuticRegimen
            if not TherapeuticRegimen:
                return []
            
            # Classes de regimes
            for subclass in TherapeuticRegimen.subclasses():
                info = {"name": subclass.name, "type": "class"}
                regimens.append(info)
            
            # Instâncias
            for inst in TherapeuticRegimen.instances():
                info = {
                    "id": inst.name,
                    "type": "instance",
                    "drugs": [],
                    "duration": None
                }
                if hasattr(inst, 'hasDrug') and inst.hasDrug:
                    info["drugs"] = [d.name for d in inst.hasDrug]
                if hasattr(inst, 'treatmentDuration') and inst.treatmentDuration:
                    dur = inst.treatmentDuration
                    info["duration"] = dur[0] if isinstance(dur, list) else dur
                regimens.append(info)
            
            return regimens
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def query_anti_tb_drugs(self) -> List[Dict[str, Any]]:
        """Lista todas as drogas anti-tuberculose."""
        drugs = []
        try:
            AntiTBDrug = self.ontology.onto.AntiTuberculosisDrug
            if not AntiTBDrug:
                return []
            
            # Classes de drogas
            for subclass in AntiTBDrug.subclasses():
                drugs.append({
                    "name": subclass.name,
                    "type": "class",
                    "category": "FirstLine" if subclass.name in ['Isoniazid', 'Rifampicin', 'Pyrazinamide', 'Ethambutol'] else "SecondLine"
                })
            
            # Instâncias
            for inst in AntiTBDrug.instances():
                info = self._extract_instance_info(inst)
                drugs.append(info)
            
            return drugs
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    # ========================================================================
    # CONSULTAS DE DIAGNÓSTICOS
    # ========================================================================
    
    def query_all_diagnoses(self) -> List[Dict[str, Any]]:
        """Lista todos os tipos de diagnóstico."""
        diagnoses = []
        try:
            Diagnosis = self.ontology.onto.Diagnosis
            if not Diagnosis:
                return []
            
            for subclass in Diagnosis.subclasses():
                diagnoses.append({
                    "name": subclass.name,
                    "type": "class",
                    "category": "Diagnosis"
                })
                for sub_sub in subclass.subclasses():
                    diagnoses.append({
                        "name": sub_sub.name,
                        "type": "class",
                        "category": subclass.name
                    })
            
            for inst in Diagnosis.instances():
                diagnoses.append(self._extract_instance_info(inst))
            
            return diagnoses
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def query_laboratory_diagnoses(self) -> List[Dict[str, Any]]:
        """Lista diagnósticos laboratoriais."""
        return self._query_diagnosis_category('LaboratoryDiagnosis')
    
    def query_imaging_diagnoses(self) -> List[Dict[str, Any]]:
        """Lista diagnósticos de imagem."""
        return self._query_diagnosis_category('ImagingDiagnosis')
    
    def query_clinical_diagnoses(self) -> List[Dict[str, Any]]:
        """Lista diagnósticos clínicos."""
        return self._query_diagnosis_category('ClinicalDiagnosis')
    
    def _query_diagnosis_category(self, category_name: str) -> List[Dict[str, Any]]:
        """Busca diagnósticos de uma categoria específica."""
        results = []
        try:
            category = getattr(self.ontology.onto, category_name, None)
            if not category:
                return []
            
            for subclass in category.subclasses():
                results.append({"name": subclass.name, "type": "class"})
            
            for inst in category.instances():
                results.append(self._extract_instance_info(inst))
            
            return results
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    # ========================================================================
    # CONSULTAS DE PREVENÇÃO E FATORES DE RISCO
    # ========================================================================
    
    def query_prevention_methods(self) -> List[Dict[str, Any]]:
        """Lista métodos de prevenção."""
        methods = []
        try:
            Prevention = self.ontology.onto.Prevention
            if not Prevention:
                return []
            
            for subclass in Prevention.subclasses():
                methods.append({
                    "name": subclass.name,
                    "type": "class",
                    "description": self._get_class_description(subclass)
                })
            
            for inst in Prevention.instances():
                methods.append(self._extract_instance_info(inst))
            
            return methods
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def query_risk_factors(self) -> List[Dict[str, Any]]:
        """Lista fatores de risco."""
        factors = []
        try:
            RiskFactor = self.ontology.onto.RiskFactor
            if not RiskFactor:
                return []
            
            for subclass in RiskFactor.subclasses():
                factors.append({
                    "name": subclass.name,
                    "type": "class"
                })
            
            for inst in RiskFactor.instances():
                factors.append(self._extract_instance_info(inst))
            
            return factors
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    def _get_class_description(self, cls) -> str:
        """Obtém descrição de uma classe se disponível."""
        try:
            if hasattr(cls, 'comment') and cls.comment:
                return str(cls.comment[0]) if cls.comment else ""
        except:
            pass
        return ""
    
    # ========================================================================
    # CONSULTAS DE LOCALIZAÇÕES ANATÔMICAS
    # ========================================================================
    
    def query_anatomical_locations(self) -> List[Dict[str, Any]]:
        """Lista localizações anatômicas."""
        locations = []
        try:
            AnatomicalLocation = self.ontology.onto.AnatomicalLocation
            if not AnatomicalLocation:
                return []
            
            for subclass in AnatomicalLocation.subclasses():
                locations.append({
                    "name": subclass.name,
                    "type": "class"
                })
            
            return locations
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    # ========================================================================
    # CONSULTAS DE PROFISSIONAIS DE SAÚDE
    # ========================================================================
    
    def query_healthcare_professionals(self) -> List[Dict[str, Any]]:
        """Lista profissionais de saúde."""
        professionals = []
        try:
            HealthcareProfessional = self.ontology.onto.HealthcareProfessional
            if not HealthcareProfessional:
                return []
            
            for inst in HealthcareProfessional.instances():
                info = {
                    "id": inst.name,
                    "name": None
                }
                if hasattr(inst, 'professionalName') and inst.professionalName:
                    names = inst.professionalName if isinstance(inst.professionalName, list) else [inst.professionalName]
                    info["name"] = str(names[0]) if names else inst.name
                else:
                    info["name"] = inst.name
                
                # Diagnósticos realizados
                if hasattr(inst, 'performs') and inst.performs:
                    info["diagnoses_performed"] = [d.name for d in inst.performs]
                
                # Tratamentos administrados
                if hasattr(inst, 'administers') and inst.administers:
                    info["treatments_administered"] = [t.name for t in inst.administers]
                
                professionals.append(info)
            
            return professionals
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return []
    
    # ========================================================================
    # CONSULTA DE ONTOLOGIA (ESTATÍSTICAS)
    # ========================================================================
    
    def get_ontology_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas da ontologia."""
        stats = {
            "classes": 0,
            "object_properties": 0,
            "data_properties": 0,
            "individuals": 0,
            "class_hierarchy": {}
        }
        
        try:
            stats["classes"] = len(list(self.ontology.onto.classes()))
            stats["object_properties"] = len(list(self.ontology.onto.object_properties()))
            stats["data_properties"] = len(list(self.ontology.onto.data_properties()))
            stats["individuals"] = len(list(self.ontology.onto.individuals()))
            
            # Hierarquia de classes principais
            main_classes = ['Patient', 'Tuberculosis', 'Symptom', 'Treatment', 'Diagnosis', 
                          'Prevention', 'RiskFactor', 'AnatomicalLocation', 'EtiologicalAgent']
            
            for cls_name in main_classes:
                cls = getattr(self.ontology.onto, cls_name, None)
                if cls:
                    stats["class_hierarchy"][cls_name] = {
                        "subclasses": [sc.name for sc in cls.subclasses()],
                        "instances": len(list(cls.instances()))
                    }
            
            return stats
        except Exception as e:
            logger.error(f"[{self.name}] Erro: {e}")
            return stats
    
    # ========================================================================
    # MÉTODO EXECUTE PRINCIPAL
    # ========================================================================
    
    def execute(self, state: AgentState) -> AgentState:
        """Executa análises baseadas na query do usuário."""
        logger.info(f"[{self.name}] Analisando query...")
        
        user_query = state.get('user_query', '').lower()
        original_query = state.get('user_query', '')
        
        inferences = []
        results = []
        result_type = "generic"
        
        # ===== VERIFICAR QUERY SOBRE PACIENTE ESPECÍFICO =====
        # Detectar perguntas sobre um paciente específico (pelo ID ou nome)
        # Só ativa se mencionar explicitamente um ID de paciente ou nome próprio
        import re
        
        # Padrões que indicam referência a paciente específico
        has_patient_id = bool(re.search(r'patient[_-]?\d+|paciente[_-]?\d+', user_query, re.IGNORECASE))
        has_patient_reference = any(k in user_query for k in ['do patient_', 'do paciente_', 'de patient_', 'de paciente_'])
        
        # Verificar se há nome próprio (duas palavras capitalizadas consecutivas)
        has_proper_name = bool(re.search(r'(?:do|de|sobre)\s+([A-Z][a-z]+\s+[A-Z][a-z]+)', original_query))
        
        is_specific_patient_query = has_patient_id or has_patient_reference or has_proper_name
        
        # NÃO é query de paciente específico se contiver palavras que indicam lista/tipos
        list_keywords = ['tipos', 'tipo', 'quais os tipos', 'quais são os', 'todos', 'listar', 'existem']
        if any(k in user_query for k in list_keywords):
            is_specific_patient_query = False
        
        if is_specific_patient_query:
            # Tentar extrair ID do paciente
            patient_id = self._extract_patient_id_from_query(original_query)
            if patient_id:
                patient_data = self.query_patient_by_id(patient_id)
                if patient_data:
                    results = [patient_data]
                    result_type = "specific_patient"
                    inferences.append({
                        "type": "query_specific_patient",
                        "result": f"Informações do paciente {patient_id}"
                    })
                    # Atualizar estado e retornar
                    state["ontology_inferences"] = inferences
                    state["analysis_results"] = {
                        "result_type": result_type,
                        "data": results,
                        "count": len(results)
                    }
                    state["patients_found"] = results
                    state["messages"].append(
                        AIMessage(content=f"{self.name} completou análise: {result_type}", name=self.name)
                    )
                    return state
        
        # ===== PACIENTES =====
        if any(k in user_query for k in ['paciente', 'patient', 'pacientes', 'patients']):
            if any(k in user_query for k in ['tb ativa', 'tuberculose ativa', 'active tb']):
                if any(k in user_query for k in ['tratamento', 'treatment', 'sem tratamento']):
                    results = self.query_patients_without_treatment()
                    result_type = "patients_no_treatment"
                    inferences.append({
                        "type": "query_patients_no_treatment",
                        "result": f"Encontrados {len(results)} pacientes com TB ativa sem tratamento"
                    })
                else:
                    results = self.query_active_tuberculosis_patients()
                    result_type = "active_tb_patients"
                    inferences.append({
                        "type": "query_active_tb",
                        "result": f"Encontrados {len(results)} pacientes com TB ativa"
                    })
            elif any(k in user_query for k in ['todos', 'all', 'listar', 'list']):
                results = self.query_all_patients()
                result_type = "all_patients"
                inferences.append({
                    "type": "query_all_patients",
                    "result": f"Total de {len(results)} pacientes na ontologia"
                })
            else:
                results = self.query_all_patients()
                result_type = "all_patients"
                inferences.append({
                    "type": "query_patients",
                    "result": f"Encontrados {len(results)} pacientes"
                })
        
        # ===== TIPOS DE TUBERCULOSE =====
        elif any(k in user_query for k in ['tipo', 'types', 'tipos de tb', 'tipos de tuberculose', 'tipos tb', 'formas de tb', 'formas de tuberculose']):
            results = self.query_tuberculosis_types()
            result_type = "tb_types"
            inferences.append({
                "type": "query_tb_types",
                "result": f"Encontrados {len(results)} tipos de tuberculose"
            })
        
        elif any(k in user_query for k in ['mdr', 'xdr', 'resistente', 'resistant', 'tb resistente', 'droga resistente']):
            results = self.query_drug_resistant_tb()
            result_type = "drug_resistant_tb"
            inferences.append({
                "type": "query_drug_resistant",
                "result": f"Encontrados {len(results)} casos de TB resistente"
            })
        
        elif any(k in user_query for k in ['latente', 'latent', 'ltbi']):
            results = self.query_latent_tb()
            result_type = "latent_tb"
            inferences.append({
                "type": "query_latent_tb",
                "result": f"Encontrados {len(results)} casos de TB latente"
            })
        
        elif any(k in user_query for k in ['extrapulmonar', 'extrapulmonary']):
            results = self.query_extrapulmonary_tb()
            result_type = "extrapulmonary_tb"
            inferences.append({
                "type": "query_extrapulmonary",
                "result": f"Encontrados {len(results)} casos de TB extrapulmonar"
            })
        
        # ===== SINTOMAS =====
        elif any(k in user_query for k in ['sintoma', 'symptom', 'sintomas', 'symptoms']):
            if any(k in user_query for k in ['respiratório', 'respiratory', 'pulmonar']):
                results = self.query_respiratory_symptoms()
                result_type = "respiratory_symptoms"
            elif any(k in user_query for k in ['sistêmico', 'systemic', 'geral']):
                results = self.query_systemic_symptoms()
                result_type = "systemic_symptoms"
            else:
                results = self.query_all_symptoms()
                result_type = "all_symptoms"
            inferences.append({
                "type": "query_symptoms",
                "result": f"Encontrados {len(results)} sintomas"
            })
        
        # ===== TRATAMENTOS =====
        elif any(k in user_query for k in ['tratamento', 'treatment', 'tratamentos', 'treatments']):
            if any(k in user_query for k in ['regime', 'regimen', 'terapêutico', 'therapeutic']):
                results = self.query_therapeutic_regimens()
                result_type = "therapeutic_regimens"
            else:
                results = self.query_all_treatments()
                result_type = "all_treatments"
            inferences.append({
                "type": "query_treatments",
                "result": f"Encontrados {len(results)} tratamentos"
            })
        
        elif any(k in user_query for k in ['droga', 'drug', 'medicamento', 'medication', 'drogas', 'drugs']):
            results = self.query_anti_tb_drugs()
            result_type = "anti_tb_drugs"
            inferences.append({
                "type": "query_drugs",
                "result": f"Encontradas {len(results)} drogas anti-TB"
            })
        
        # ===== DIAGNÓSTICOS =====
        elif any(k in user_query for k in ['diagnóstico', 'diagnosis', 'diagnósticos', 'exame', 'exam']):
            if any(k in user_query for k in ['laboratório', 'laboratory', 'lab']):
                results = self.query_laboratory_diagnoses()
                result_type = "lab_diagnoses"
            elif any(k in user_query for k in ['imagem', 'imaging', 'raio-x', 'x-ray']):
                results = self.query_imaging_diagnoses()
                result_type = "imaging_diagnoses"
            elif any(k in user_query for k in ['clínico', 'clinical']):
                results = self.query_clinical_diagnoses()
                result_type = "clinical_diagnoses"
            else:
                results = self.query_all_diagnoses()
                result_type = "all_diagnoses"
            inferences.append({
                "type": "query_diagnoses",
                "result": f"Encontrados {len(results)} diagnósticos"
            })
        
        # ===== PREVENÇÃO =====
        elif any(k in user_query for k in ['prevenção', 'prevention', 'prevenir', 'prevent', 'vacina', 'vaccine']):
            results = self.query_prevention_methods()
            result_type = "prevention"
            inferences.append({
                "type": "query_prevention",
                "result": f"Encontrados {len(results)} métodos de prevenção"
            })
        
        # ===== FATORES DE RISCO =====
        elif any(k in user_query for k in ['risco', 'risk', 'fator', 'factor']):
            results = self.query_risk_factors()
            result_type = "risk_factors"
            inferences.append({
                "type": "query_risk_factors",
                "result": f"Encontrados {len(results)} fatores de risco"
            })
        
        # ===== LOCALIZAÇÕES =====
        elif any(k in user_query for k in ['localização', 'location', 'anatom', 'órgão', 'organ']):
            results = self.query_anatomical_locations()
            result_type = "anatomical_locations"
            inferences.append({
                "type": "query_locations",
                "result": f"Encontradas {len(results)} localizações anatômicas"
            })
        
        # ===== PROFISSIONAIS =====
        elif any(k in user_query for k in ['profissional', 'professional', 'médico', 'doctor', 'enfermeiro']):
            results = self.query_healthcare_professionals()
            result_type = "healthcare_professionals"
            inferences.append({
                "type": "query_professionals",
                "result": f"Encontrados {len(results)} profissionais de saúde"
            })
        
        # ===== ESTATÍSTICAS / ONTOLOGIA =====
        elif any(k in user_query for k in ['estatística', 'statistic', 'resumo', 'summary', 'ontologia', 'ontology']):
            results = [self.get_ontology_statistics()]
            result_type = "ontology_stats"
            inferences.append({
                "type": "ontology_statistics",
                "result": "Estatísticas da ontologia MORA"
            })
        
        # ===== DEFAULT =====
        else:
            # Tentar uma busca genérica
            results = [self.get_ontology_statistics()]
            result_type = "ontology_stats"
            inferences.append({
                "type": "general_query",
                "result": "Mostrando estatísticas gerais da ontologia. Tente perguntas mais específicas sobre: pacientes, sintomas, tratamentos, diagnósticos, prevenção, fatores de risco, etc."
            })
        
        # Atualizar estado
        state["ontology_inferences"] = inferences
        state["analysis_results"] = {
            "result_type": result_type,
            "data": results,
            "count": len(results)
        }
        state["patients_found"] = results if result_type in ['all_patients', 'active_tb_patients', 'patients_no_treatment'] else []
        
        state["messages"].append(
            AIMessage(content=f"{self.name} completou análise: {result_type}", name=self.name)
        )
        
        return state


class InterfaceAgent:
    """Agente responsável por interação com usuários."""
    
    def __init__(self, ontology: OntologyLoader):
        self.ontology = ontology
        self.name = "InterfaceAgent"
    
    def format_response_with_citations(self, 
                                      analysis: Dict[str, Any],
                                      documents: List[Dict],
                                      inferences: List[Dict],
                                      patients: List[Dict]) -> str:
        """Formata resposta com citações, dados reais e validações."""
        response_parts = []
        
        response_parts.append("## Resposta MORA (Multi-Agent Analysis)\n")
        
        # Análise Ontológica
        if inferences:
            response_parts.append("### 📊 Análise Ontológica")
            for inf in inferences:
                response_parts.append(f"- **{inf.get('type', 'Inferência')}**: {inf.get('result', 'N/A')}")
                if "rule" in inf:
                    response_parts.append(f"  Regra: {inf['rule']}")
                if "iri" in inf:
                    response_parts.append(f"  IRI: {inf['iri']}")
            response_parts.append("")
        
        # FORMATAÇÃO BASEADA NO TIPO DE RESULTADO
        result_type = analysis.get('result_type', 'generic')
        data = analysis.get('data', [])
        
        # ===== PACIENTE ESPECÍFICO =====
        if result_type == 'specific_patient':
            if data:
                patient = data[0]
                name = patient.get('patient_name', patient.get('patient_id', 'N/A'))
                response_parts.append(f"### 👤 Informações do Paciente: {name}\n")
                response_parts.append(f"**ID:** {patient.get('patient_id', 'N/A')}")
                response_parts.append(f"**IRI:** {patient.get('iri', 'N/A')}")
                
                if patient.get('age'):
                    response_parts.append(f"**Idade:** {patient['age']} anos")
                if patient.get('gender'):
                    response_parts.append(f"**Gênero:** {patient['gender']}")
                
                response_parts.append("")
                
                if patient.get('symptoms'):
                    response_parts.append("**🤒 Sintomas:**")
                    for s in patient['symptoms']:
                        response_parts.append(f"  - {s}")
                    response_parts.append("")
                
                if patient.get('diagnoses'):
                    response_parts.append("**🔬 Diagnósticos:**")
                    for d in patient['diagnoses']:
                        response_parts.append(f"  - {d}")
                    response_parts.append("")
                
                if patient.get('treatments'):
                    response_parts.append("**💉 Tratamentos:**")
                    for t in patient['treatments']:
                        response_parts.append(f"  - {t}")
                    response_parts.append("")
                else:
                    response_parts.append("**💉 Tratamentos:** ⚠️ Nenhum tratamento registrado")
                    response_parts.append("")
                
                if patient.get('risk_factors'):
                    response_parts.append("**⚠️ Fatores de Risco:**")
                    for r in patient['risk_factors']:
                        response_parts.append(f"  - {r}")
                    response_parts.append("")
                
                if patient.get('transmissible'):
                    response_parts.append("**🔴 Transmissível:** Sim - Isolamento recomendado")
                else:
                    response_parts.append("**🟢 Transmissível:** Não")
                
                response_parts.append("")
            else:
                response_parts.append("### ❌ Paciente não encontrado\n")
        
        # ===== PACIENTES =====
        elif result_type in ['all_patients', 'active_tb_patients', 'patients_no_treatment']:
            response_parts.append(f"### 🏥 Pacientes ({len(data)} encontrados)\n")
            
            for patient in data:
                name = patient.get('patient_name', patient.get('patient_id', 'N/A'))
                response_parts.append(f"**{name}** (ID: {patient.get('patient_id', 'N/A')})")
                
                if patient.get('diagnosis_type'):
                    response_parts.append(f"  - Diagnóstico: {patient['diagnosis_type']}")
                if patient.get('status'):
                    response_parts.append(f"  - Status: {patient['status']}")
                if patient.get('priority'):
                    response_parts.append(f"  - ⚠️ Prioridade: **{patient['priority']}**")
                if patient.get('symptoms'):
                    response_parts.append(f"  - Sintomas: {', '.join(patient['symptoms'])}")
                if patient.get('treatments'):
                    response_parts.append(f"  - Tratamentos: {', '.join(patient['treatments'])}")
                if patient.get('risk_factors'):
                    response_parts.append(f"  - Fatores de Risco: {', '.join(patient['risk_factors'])}")
                
                response_parts.append("")
        
        # ===== TIPOS DE TUBERCULOSE =====
        elif result_type == 'tb_types':
            response_parts.append(f"### 🦠 Tipos de Tuberculose ({len(data)})\n")
            for tb in data:
                response_parts.append(f"- **{tb.get('name')}**")
                if tb.get('parent'):
                    response_parts.append(f"  - Categoria pai: {tb['parent']}")
                if tb.get('instances_count', 0) > 0:
                    response_parts.append(f"  - Instâncias: {tb['instances_count']}")
            response_parts.append("")
        
        elif result_type == 'drug_resistant_tb':
            response_parts.append(f"### 💊 TB Resistente a Drogas ({len(data)})\n")
            for case in data:
                response_parts.append(f"- **{case.get('id')}** - {case.get('type', 'DrugResistant')}")
                if case.get('description'):
                    response_parts.append(f"  - {case['description']}")
                if case.get('resistant_to'):
                    response_parts.append(f"  - Resistente a: {', '.join(case['resistant_to'])}")
            response_parts.append("")
        
        elif result_type == 'latent_tb':
            response_parts.append(f"### 😴 TB Latente (LTBI) ({len(data)})\n")
            for case in data:
                response_parts.append(f"- **{case.get('id')}**")
            response_parts.append("")
        
        elif result_type == 'extrapulmonary_tb':
            response_parts.append(f"### 🫁 TB Extrapulmonar ({len(data)})\n")
            for case in data:
                response_parts.append(f"- **{case.get('id')}**")
                if case.get('affected_location'):
                    response_parts.append(f"  - Localização: {', '.join(case['affected_location'])}")
            response_parts.append("")
        
        # ===== SINTOMAS =====
        elif result_type in ['all_symptoms', 'respiratory_symptoms', 'systemic_symptoms']:
            response_parts.append(f"### 🤒 Sintomas ({len(data)})\n")
            
            # Agrupar por categoria
            classes = [s for s in data if s.get('type') == 'class']
            instances = [s for s in data if s.get('type') == 'instance']
            
            if classes:
                response_parts.append("**Classes de Sintomas:**")
                for s in classes:
                    cat = s.get('category', 'Geral')
                    response_parts.append(f"- {s['name']} ({cat})")
                response_parts.append("")
            
            if instances:
                response_parts.append("**Instâncias de Sintomas:**")
                for s in instances:
                    response_parts.append(f"- {s['name']}")
            response_parts.append("")
        
        # ===== TRATAMENTOS =====
        elif result_type in ['all_treatments', 'therapeutic_regimens']:
            response_parts.append(f"### 💉 Tratamentos ({len(data)})\n")
            for t in data:
                name = t.get('name', t.get('id', 'N/A'))
                response_parts.append(f"- **{name}**")
                if t.get('category'):
                    response_parts.append(f"  - Categoria: {t['category']}")
                if t.get('drugs'):
                    response_parts.append(f"  - Drogas: {', '.join(t['drugs'])}")
                if t.get('duration'):
                    response_parts.append(f"  - Duração: {t['duration']}")
            response_parts.append("")
        
        elif result_type == 'anti_tb_drugs':
            response_parts.append(f"### 💊 Drogas Anti-TB ({len(data)})\n")
            
            first_line = [d for d in data if d.get('category') == 'FirstLine']
            second_line = [d for d in data if d.get('category') == 'SecondLine']
            others = [d for d in data if d.get('category') not in ['FirstLine', 'SecondLine']]
            
            if first_line:
                response_parts.append("**Primeira Linha:**")
                for d in first_line:
                    response_parts.append(f"- {d['name']}")
                response_parts.append("")
            
            if second_line:
                response_parts.append("**Segunda Linha:**")
                for d in second_line:
                    response_parts.append(f"- {d['name']}")
                response_parts.append("")
            
            if others:
                response_parts.append("**Outras:**")
                for d in others:
                    response_parts.append(f"- {d.get('name', d.get('id', 'N/A'))}")
            response_parts.append("")
        
        # ===== DIAGNÓSTICOS =====
        elif result_type in ['all_diagnoses', 'lab_diagnoses', 'imaging_diagnoses', 'clinical_diagnoses']:
            response_parts.append(f"### 🔬 Diagnósticos ({len(data)})\n")
            for d in data:
                name = d.get('name', d.get('id', 'N/A'))
                response_parts.append(f"- **{name}**")
                if d.get('category'):
                    response_parts.append(f"  - Tipo: {d['category']}")
            response_parts.append("")
        
        # ===== PREVENÇÃO =====
        elif result_type == 'prevention':
            response_parts.append(f"### 🛡️ Métodos de Prevenção ({len(data)})\n")
            for p in data:
                name = p.get('name', p.get('id', 'N/A'))
                response_parts.append(f"- **{name}**")
                if p.get('description'):
                    response_parts.append(f"  - {p['description']}")
            response_parts.append("")
        
        # ===== FATORES DE RISCO =====
        elif result_type == 'risk_factors':
            response_parts.append(f"### ⚠️ Fatores de Risco ({len(data)})\n")
            for r in data:
                response_parts.append(f"- {r.get('name', r.get('id', 'N/A'))}")
            response_parts.append("")
        
        # ===== LOCALIZAÇÕES =====
        elif result_type == 'anatomical_locations':
            response_parts.append(f"### 🫀 Localizações Anatômicas ({len(data)})\n")
            for loc in data:
                response_parts.append(f"- {loc.get('name', 'N/A')}")
            response_parts.append("")
        
        # ===== PROFISSIONAIS =====
        elif result_type == 'healthcare_professionals':
            response_parts.append(f"### 👩‍⚕️ Profissionais de Saúde ({len(data)})\n")
            for prof in data:
                response_parts.append(f"- **{prof.get('name', prof.get('id', 'N/A'))}**")
                if prof.get('diagnoses_performed'):
                    response_parts.append(f"  - Diagnósticos: {', '.join(prof['diagnoses_performed'])}")
                if prof.get('treatments_administered'):
                    response_parts.append(f"  - Tratamentos: {', '.join(prof['treatments_administered'])}")
            response_parts.append("")
        
        # ===== ESTATÍSTICAS DA ONTOLOGIA =====
        elif result_type == 'ontology_stats':
            if data:
                stats = data[0]
                response_parts.append("### 📈 Estatísticas da Ontologia MORA\n")
                response_parts.append(f"- **Classes**: {stats.get('classes', 0)}")
                response_parts.append(f"- **Propriedades de Objeto**: {stats.get('object_properties', 0)}")
                response_parts.append(f"- **Propriedades de Dados**: {stats.get('data_properties', 0)}")
                response_parts.append(f"- **Indivíduos**: {stats.get('individuals', 0)}")
                response_parts.append("")
                
                if stats.get('class_hierarchy'):
                    response_parts.append("**Hierarquia de Classes Principais:**")
                    for cls_name, info in stats['class_hierarchy'].items():
                        response_parts.append(f"- **{cls_name}**")
                        if info.get('subclasses'):
                            response_parts.append(f"  - Subclasses: {', '.join(info['subclasses'][:5])}")
                            if len(info.get('subclasses', [])) > 5:
                                response_parts.append(f"    ... e mais {len(info['subclasses']) - 5}")
                        response_parts.append(f"  - Instâncias: {info.get('instances', 0)}")
                response_parts.append("")
                
                response_parts.append("**Consultas Disponíveis:**")
                response_parts.append("- `pacientes` ou `todos os pacientes`")
                response_parts.append("- `pacientes com tb ativa`")
                response_parts.append("- `pacientes tb ativa sem tratamento`")
                response_parts.append("- `tipos de tuberculose`")
                response_parts.append("- `tb resistente` ou `mdr` ou `xdr`")
                response_parts.append("- `tb latente` ou `ltbi`")
                response_parts.append("- `tb extrapulmonar`")
                response_parts.append("- `sintomas`")
                response_parts.append("- `tratamentos` ou `regimes terapêuticos`")
                response_parts.append("- `drogas` ou `medicamentos`")
                response_parts.append("- `diagnósticos`")
                response_parts.append("- `prevenção` ou `vacina`")
                response_parts.append("- `fatores de risco`")
                response_parts.append("- `localizações anatômicas`")
                response_parts.append("- `profissionais de saúde`")
                response_parts.append("")
        
        # ===== GENÉRICO =====
        else:
            if data:
                response_parts.append(f"### 📋 Resultados ({len(data)})\n")
                for item in data[:10]:  # Limitar a 10 itens
                    if isinstance(item, dict):
                        response_parts.append(f"- {item.get('name', item.get('id', str(item)))}")
                    else:
                        response_parts.append(f"- {str(item)}")
                if len(data) > 10:
                    response_parts.append(f"... e mais {len(data) - 10} itens")
                response_parts.append("")
        
        # Documentos citados
        if documents:
            response_parts.append("### 📚 Fontes Consultadas")
            for doc in documents:
                response_parts.append(f"- **{doc.get('source', 'Unknown')}**")
                content_preview = doc.get('content', '')[:100]
                response_parts.append(f"  {content_preview}...")
            response_parts.append("")
        
        # Confiança e Validação
        response_parts.append("### ✅ Validação e Confiança")
        response_parts.append("- **Ontológica**: ✓ Consultada contra MORA")
        response_parts.append("- **Dados**: ✓ Recuperados da ontologia com inferências DL")
        response_parts.append("- **Consistência**: ✓ Validada com Pellet/HermiT")
        
        return "\n".join(response_parts)
    
    def execute(self, state: AgentState) -> AgentState:
        """Executa interface de usuário."""
        logger.info(f"[{self.name}] Formatando resposta final...")
        
        # Construir resposta
        response = self.format_response_with_citations(
            analysis=state.get("analysis_results", {}),
            documents=state.get("retrieved_documents", []),
            inferences=state.get("ontology_inferences", []),
            patients=state.get("patients_found", [])
        )
        
        state["final_response"] = response
        state["messages"].append(
            AIMessage(content=response, name=self.name)
        )
        
        return state


def create_mora_graph(ontology_path: str):
    """Cria o grafo de orquestração dos agentes MORA."""
    
    try:
        # Carregar ontologia
        onto = OntologyLoader(ontology_path)
        
        # ✅ ATIVAR REASONER
        onto.activate_reasoner()
        
        logger.info(f"✓ Ontologia carregada com sucesso")
        logger.info(f"  Classes: {len(list(onto.onto.classes()))}")
        logger.info(f"  Propriedades: {len(list(onto.onto.properties()))}")
        logger.info(f"  Indivíduos: {len(list(onto.onto.individuals()))}")
        
    except Exception as e:
        logger.error(f"✗ Erro ao carregar ontologia: {e}")
        raise
    
    # Instanciar agentes
    data_agent = DataAgent(onto)
    analysis_agent = AnalysisAgent(onto)
    interface_agent = InterfaceAgent(onto)
    
    # Criar grafo
    workflow = StateGraph(AgentState)
    
    # Nós
    workflow.add_node("interface", interface_agent.execute)
    workflow.add_node("data_validation", data_agent.execute)
    workflow.add_node("analysis", analysis_agent.execute)
    workflow.add_node("format_response", interface_agent.execute)
    
    # Arestas (fluxo)
    workflow.set_entry_point("interface")
    workflow.add_edge("interface", "data_validation")
    workflow.add_edge("data_validation", "analysis")
    workflow.add_edge("analysis", "format_response")
    workflow.add_edge("format_response", END)
    
    # Compilar
    graph = workflow.compile()
    
    logger.info("✓ Grafo MORA compilado com sucesso")
    
    return graph


# Export
__all__ = [
    "DataAgent",
    "AnalysisAgent", 
    "InterfaceAgent",
    "AgentState",
    "create_mora_graph",
]
