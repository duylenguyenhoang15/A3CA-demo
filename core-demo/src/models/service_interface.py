from typing import List, Optional, Dict, Any
from .base import ARXMLBaseModel

class MethodArgument(ARXMLBaseModel):
    """Method argument definition"""
    name: str
    type_ref: str
    direction: str  # IN, OUT

class ServiceMethod(ARXMLBaseModel):
    """Service method definition"""
    name: str
    arguments: List[MethodArgument]
    fire_and_forget: bool

class ServiceInterface(ARXMLBaseModel):
    """Service interface with methods"""
    major_version: int
    minor_version: int
    methods: List[ServiceMethod]
    events: List[Dict[str, Any]] = []
    fields: List[Dict[str, Any]] = []