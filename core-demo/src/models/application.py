from typing import List, Optional, Dict, Any
from .base import ARXMLBaseModel

class Executable(ARXMLBaseModel):
    """Executable information"""
    category: str
    build_type: str
    logging_behavior: str
    reporting_behavior: str
    root_sw_component: str

class Process(ARXMLBaseModel):
    """Process information"""
    design_ref: str
    executable_ref: str
    log_trace_level: str
    log_trace_path: str
    log_modes: List[str]
    process_desc: str
    process_id: str
    state_machine_ref: str

class ProcessDesign(ARXMLBaseModel):
    """Process design information"""
    executable_ref: str

class PortPrototype(ARXMLBaseModel):
    """Port prototype information"""
    port_type: str  # P-PORT or R-PORT
    provided_interface: str
    communication_specs: List[Dict[str, Any]]

class SwComponent(ARXMLBaseModel):
    """Software Component information"""
    component_type: str
    ports: List[PortPrototype]

class ProcessToMachineMapping(ARXMLBaseModel):
    """Process to Machine mapping"""
    process_ref: str
    machine_ref: str

class StartupConfig(ARXMLBaseModel):
    """Startup configuration"""
    scheduling_policy: str
    scheduling_priority: int
    enter_timeout: float
    exit_timeout: float

class Application(ARXMLBaseModel):
    """Complete Application information"""
    executable: Optional[Executable] = None
    process: Optional[Process] = None
    process_design: Optional[ProcessDesign] = None
    sw_component: Optional[SwComponent] = None
    machine_mapping: Optional[ProcessToMachineMapping] = None
    startup_config: Optional[StartupConfig] = None