from typing import List, Optional
from .base import ARXMLBaseModel

class ServiceInterface(ARXMLBaseModel):
    """Service Interface definition"""
    version: str = "1.0.0"
    operations: List[str] = []  # Method/Event names
    service_interface_type: str  # ClientServer or SomeIP

class ServiceInstance(ARXMLBaseModel):
    """Service Instance deployment"""
    service_interface: str  # Reference to ServiceInterface
    instance_id: str
    machine_binding: Optional[str] = None  # Reference to Machine
    process_binding: Optional[str] = None  # Reference to Process

class Port(ARXMLBaseModel):
    """Communication Port"""
    service_interface: str
    service_instance: Optional[str] = None
    direction: str  # 'PROVIDED' or 'REQUIRED'

class CommunicationSetup(ARXMLBaseModel):
    """Complete communication setup for a system"""
    service_interfaces: List[ServiceInterface] = []
    service_instances: List[ServiceInstance] = []
    ports: List[Port] = []