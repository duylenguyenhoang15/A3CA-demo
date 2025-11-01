from typing import List, Optional, Dict, Any
from .base import ARXMLBaseModel

class RequiredServiceInstance(ARXMLBaseModel):
    """Required Service Instance"""
    service_interface_deployment_ref: str
    method_request_props: List[ServiceMethodProps]  # METHOD-REQUEST-PROPSS
    required_event_groups: List[RequiredEventGroup]
    required_minor_version: int
    required_service_instance_id: int
    version_driven_find_behavior: str

class RequiredEventGroup(ARXMLBaseModel):
    """Required Event Group"""
    event_group_ref: str
    sd_client_timing_config_ref: str

class ServiceTimingConfig(ARXMLBaseModel):
    """Service Timing Configuration"""
    request_response_delay_min: float
    request_response_delay_max: float
    subscribe_retry_delay: float
    subscribe_retry_max: int
    time_to_live: int

# Cập nhật ServiceDeployment class
class ServiceDeployment(ARXMLBaseModel):
    """Complete Service Deployment information"""
    service_instance_to_machine_mappings: List[ServiceInstanceToMachineMapping]
    service_instance_to_port_mappings: List[ServiceInstanceToPortMapping]
    provided_service_instances: List[ProvidedServiceInstance]
    required_service_instances: List[RequiredServiceInstance]  # NEW
    timing_configs: List[ServiceTimingConfig]  # NEW