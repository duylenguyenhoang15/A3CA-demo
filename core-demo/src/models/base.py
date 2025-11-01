from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class ErrorType(str, Enum):
    SYNTACTIC = "SYNTACTIC"
    SEMANTIC = "SEMANTIC"
    DEPLOYMENT = "DEPLOYMENT"
    OPTIMIZATION = "OPTIMIZATION"

class ARXMLBaseModel(BaseModel):
    """Base model for all ARXML elements"""
    arxml_path: str = Field(..., description="XPath to the element in ARXML")
    name: str = Field(..., description="Short name of the element")
    
    class Config:
        arbitrary_types_allowed = True