from typing import List, Optional, Dict, Any
from .base import ARXMLBaseModel

class CppPrimitiveType(ARXMLBaseModel):
    """Primitive C++ type (e.g., uint8_t, float)"""
    category: str  # VALUE, VECTOR, STRING, STRUCTURE, TYPE_REFERENCE
    type_emitter: Optional[str] = None  # e.g., "cstdint", "TYPE_EMITTER_ARA"

class CppTemplateArgument(ARXMLBaseModel):
    """Template argument for vector types"""
    template_type_ref: str  # Reference to the type used in template

class CppVectorType(ARXMLBaseModel):
    """Vector type (e.g., ByteArray, StringVectorType)"""
    category: str = "VECTOR"
    template_arguments: List[CppTemplateArgument] = []
    type_emitter: Optional[str] = None

class CppStructElement(ARXMLBaseModel):
    """Element of a structure"""
    name: str
    type_ref: str  # Reference to the type of the element

class CppStructType(ARXMLBaseModel):
    """Structure type (e.g., EventResult, MethodResult)"""
    category: str = "STRUCTURE"
    elements: List[CppStructElement] = []
    type_emitter: Optional[str] = None

class CppEnumValue(ARXMLBaseModel):
    """Enumeration value"""
    symbol: str
    lower_limit: str
    upper_limit: str

class CppEnumType(ARXMLBaseModel):
    """Enumeration type (via COMPU-METHOD)"""
    name: str
    category: str = "TEXTTABLE"
    values: List[CppEnumValue] = []

class CppTypeReference(ARXMLBaseModel):
    """Type reference (e.g., GenericResult)"""
    category: str = "TYPE_REFERENCE"
    type_ref: str  # Reference to the base type
    compu_method_ref: Optional[str] = None  # Reference to COMPU-METHOD for enum
    namespace: Optional[str] = None
    type_emitter: Optional[str] = None

# Union type for all C++ types
CppType = CppPrimitiveType | CppVectorType | CppStructType | CppEnumType | CppTypeReference