from typing import List, Optional, Dict, Any
from .base import ARXMLBaseModel

class NetworkEndpoint(ARXMLBaseModel):
    """Network endpoint configuration"""
    ipv4_address: str
    default_gateway: Optional[str]
    network_mask: Optional[str]

class EthernetCluster(ARXMLBaseModel):
    """Ethernet cluster configuration"""
    physical_channels: List[Dict[str, Any]]
    protocol_name: str

class MachineDesign(ARXMLBaseModel):
    """Machine design with communication"""
    communication_connectors: List[Dict[str, Any]]
    service_discovery_config: Dict[str, Any]

class Machine(ARXMLBaseModel):
    """Machine with grants and deployment"""
    machine_design_ref: str
    function_groups: List[Dict[str, Any]]
    grant_references: List[str]  # References to grants
    default_timeout: float
    network_endpoints: List[NetworkEndpoint]