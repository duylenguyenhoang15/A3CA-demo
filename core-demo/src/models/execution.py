from typing import List, Optional
from .base import ARXMLBaseModel

class Machine(ARXMLBaseModel):
    """Machine (ECU) definition"""
    processes: List[str] = []  # Reference to Process names

class Process(ARXMLBaseModel):
    """Execution Process"""
    machine_binding: Optional[str] = None  # Reference to Machine
    service_instances: List[str] = []  # Reference to ServiceInstance names
    function_groups: List[str] = []  # Reference to FunctionGroup names

class FunctionGroup(ARXMLBaseModel):
    """Function Group with dependencies"""
    dependencies: List[str] = []  # Other FunctionGroup names
    startup_delay: Optional[float] = None  # in seconds
    execution_order: Optional[int] = None

class ExecutionSetup(ARXMLBaseModel):
    """Complete execution setup"""
    machines: List[Machine] = []
    processes: List[Process] = []
    function_groups: List[FunctionGroup] = []