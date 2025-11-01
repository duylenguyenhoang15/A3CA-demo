from typing import List, Optional, Dict, Any
from .base import ARXMLBaseModel

class GrantDesign(ARXMLBaseModel):
    """Grant Design (template for grants)"""
    process_design_ref: str
    target_element_ref: str  # Event, Field, or Method
    role: Optional[str] = None  # GETTER-SETTER for fields

class EventGrant(ARXMLBaseModel):
    """Event Grant (actual deployment)"""
    design_ref: str
    service_deployment_ref: str
    service_instance_ref: str

class FieldGrant(ARXMLBaseModel):
    """Field Grant (actual deployment)"""
    design_ref: str
    service_deployment_ref: str
    service_instance_ref: str
    role: str  # GETTER-SETTER

class MethodGrant(ARXMLBaseModel):
    """Method Grant (actual deployment)"""
    design_ref: str
    service_deployment_ref: str
    service_instance_ref: str

class ApplicationGrants(ARXMLBaseModel):
    """All grants for an application"""
    event_grants: List[EventGrant] = []
    field_grants: List[FieldGrant] = []
    method_grants: List[MethodGrant] = []