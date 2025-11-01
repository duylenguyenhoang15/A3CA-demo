import os
from lxml import etree
from typing import List, Optional, Dict, Any
from models.cpp_types import *

class CppTypesParser:
    def __init__(self):
        self.namespaces = {
            'ns': 'http://autosar.org/schema/r4.0',
            'xsi': 'http://www.w3.org/2001/XMLSchema-instance'
        }

    def parse_cpp_types(self, file_path: str) -> Dict[str, Any]:
        """Parse C++ types from ARXML file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"ARXML file not found: {file_path}")

        print(f"Parsing C++ types from: {file_path}")
        tree = etree.parse(file_path)
        root = tree.getroot()

        result = {
            'primitive_types': self._parse_primitive_types(root),
            'vector_types': self._parse_vector_types(root),
            'struct_types': self._parse_struct_types(root),
            'enum_types': self._parse_enum_types(root),
            'type_references': self._parse_type_references(root)
        }

        return result

    def _parse_primitive_types(self, root) -> List[CppPrimitiveType]:
        """Parse primitive C++ types (bool, uint8_t, etc.)"""
        primitive_types = []

        # Find all STD-CPP-IMPLEMENTATION-DATA-TYPE with category VALUE
        primitive_elements = root.xpath(
            "//ns:STD-CPP-IMPLEMENTATION-DATA-TYPE[ns:CATEGORY='VALUE']",
            namespaces=self.namespaces
        )

        for elem in primitive_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                type_emitter = elem.findtext("ns:TYPE-EMITTER", namespaces=self.namespaces)

                primitive_type = CppPrimitiveType(
                    arxml_path=arxml_path,
                    name=name,
                    category="VALUE",
                    type_emitter=type_emitter
                )
                primitive_types.append(primitive_type)
                print(f"  Found primitive type: {name}")
            except Exception as e:
                print(f"  Error parsing primitive type: {e}")
                continue

        return primitive_types

    def _parse_vector_types(self, root) -> List[CppVectorType]:
        """Parse vector types (ByteArray, StringVectorType, etc.)"""
        vector_types = []

        # Find all STD-CPP-IMPLEMENTATION-DATA-TYPE with category VECTOR
        vector_elements = root.xpath(
            "//ns:STD-CPP-IMPLEMENTATION-DATA-TYPE[ns:CATEGORY='VECTOR']",
            namespaces=self.namespaces
        )

        for elem in vector_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                type_emitter = elem.findtext("ns:TYPE-EMITTER", namespaces=self.namespaces)

                # Parse template arguments
                template_args = []
                template_arg_elems = elem.findall(".//ns:CPP-TEMPLATE-ARGUMENT", namespaces=self.namespaces)
                for arg_elem in template_arg_elems:
                    template_type_ref = arg_elem.findtext("ns:TEMPLATE-TYPE-REF", namespaces=self.namespaces, default="")
                    if template_type_ref:
                        template_args.append(CppTemplateArgument(
                            arxml_path=self._get_element_path(arg_elem),
                            name=template_type_ref,  # We use the reference as name for simplicity
                            template_type_ref=template_type_ref
                        ))

                vector_type = CppVectorType(
                    arxml_path=arxml_path,
                    name=name,
                    template_arguments=template_args,
                    type_emitter=type_emitter
                )
                vector_types.append(vector_type)
                print(f"  Found vector type: {name} with {len(template_args)} template arguments")
            except Exception as e:
                print(f"  Error parsing vector type: {e}")
                continue

        return vector_types

    def _parse_struct_types(self, root) -> List[CppStructType]:
        """Parse structure types (EventResult, MethodResult, etc.)"""
        struct_types = []

        # Find all STD-CPP-IMPLEMENTATION-DATA-TYPE with category STRUCTURE
        struct_elements = root.xpath(
            "//ns:STD-CPP-IMPLEMENTATION-DATA-TYPE[ns:CATEGORY='STRUCTURE']",
            namespaces=self.namespaces
        )

        for elem in struct_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                type_emitter = elem.findtext("ns:TYPE-EMITTER", namespaces=self.namespaces)

                # Parse struct elements
                elements = []
                element_elems = elem.findall(".//ns:CPP-IMPLEMENTATION-DATA-TYPE-ELEMENT", namespaces=self.namespaces)
                for element_elem in element_elems:
                    element_name = element_elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                    type_ref_elem = element_elem.find(".//ns:TYPE-REFERENCE-REF", namespaces=self.namespaces)
                    type_ref = type_ref_elem.text if type_ref_elem is not None else ""

                    elements.append(CppStructElement(
                        arxml_path=self._get_element_path(element_elem),
                        name=element_name,
                        type_ref=type_ref
                    ))

                struct_type = CppStructType(
                    arxml_path=arxml_path,
                    name=name,
                    elements=elements,
                    type_emitter=type_emitter
                )
                struct_types.append(struct_type)
                print(f"  Found struct type: {name} with {len(elements)} elements")
            except Exception as e:
                print(f"  Error parsing struct type: {e}")
                continue

        return struct_types

    def _parse_enum_types(self, root) -> List[CppEnumType]:
        """Parse enumeration types (from COMPU-METHOD)"""
        enum_types = []

        # Find all COMPU-METHOD with category TEXTTABLE
        enum_elements = root.xpath(
            "//ns:COMPU-METHOD[ns:CATEGORY='TEXTTABLE']",
            namespaces=self.namespaces
        )

        for elem in enum_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)

                # Parse enum values
                values = []
                scale_elems = elem.findall(".//ns:COMPU-SCALE", namespaces=self.namespaces)
                for scale_elem in scale_elems:
                    symbol = scale_elem.findtext("ns:SYMBOL", namespaces=self.namespaces, default="")
                    lower_limit = scale_elem.findtext("ns:LOWER-LIMIT", namespaces=self.namespaces, default="")
                    upper_limit = scale_elem.findtext("ns:UPPER-LIMIT", namespaces=self.namespaces, default="")

                    values.append(CppEnumValue(
                        arxml_path=self._get_element_path(scale_elem),
                        symbol=symbol,
                        lower_limit=lower_limit,
                        upper_limit=upper_limit
                    ))

                enum_type = CppEnumType(
                    arxml_path=arxml_path,
                    name=name,
                    values=values
                )
                enum_types.append(enum_type)
                print(f"  Found enum type: {name} with {len(values)} values")
            except Exception as e:
                print(f"  Error parsing enum type: {e}")
                continue

        return enum_types

    def _parse_type_references(self, root) -> List[CppTypeReference]:
        """Parse type references (e.g., GenericResult)"""
        type_refs = []

        # Find all STD-CPP-IMPLEMENTATION-DATA-TYPE with category TYPE_REFERENCE
        type_ref_elements = root.xpath(
            "//ns:STD-CPP-IMPLEMENTATION-DATA-TYPE[ns:CATEGORY='TYPE_REFERENCE']",
            namespaces=self.namespaces
        )

        for elem in type_ref_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                type_emitter = elem.findtext("ns:TYPE-EMITTER", namespaces=self.namespaces)

                # Get the type reference
                type_ref_elem = elem.find(".//ns:TYPE-REFERENCE-REF", namespaces=self.namespaces)
                type_ref = type_ref_elem.text if type_ref_elem is not None else ""

                # Get COMPU-METHOD reference if exists
                compu_method_elem = elem.find(".//ns:COMPU-METHOD-REF", namespaces=self.namespaces)
                compu_method_ref = compu_method_elem.text if compu_method_elem is not None else None

                # Get namespace if exists
                namespace_elem = elem.find(".//ns:SYMBOL-PROPS/ns:SYMBOL", namespaces=self.namespaces)
                namespace = namespace_elem.text if namespace_elem is not None else None

                type_reference = CppTypeReference(
                    arxml_path=arxml_path,
                    name=name,
                    type_ref=type_ref,
                    compu_method_ref=compu_method_ref,
                    namespace=namespace,
                    type_emitter=type_emitter
                )
                type_refs.append(type_reference)
                print(f"  Found type reference: {name} -> {type_ref}")
            except Exception as e:
                print(f"  Error parsing type reference: {e}")
                continue

        return type_refs

    def _get_element_path(self, element) -> str:
        """Generate approximate XPath for an element"""
        path_parts = []
        current = element
        while current is not None:
            tag = etree.QName(current.tag).localname
            name_elem = current.find(".//ns:SHORT-NAME", namespaces=self.namespaces)
            name = name_elem.text if name_elem is not None else "unknown"
            path_parts.append(f"{tag}[@name='{name}']")
            current = current.getparent()

        return "/" + "/".join(reversed(path_parts))