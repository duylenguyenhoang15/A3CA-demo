import os
from lxml import etree
from typing import List, Optional, Dict, Any
from models.communication import *
from models.execution import *

class ARXMLParser:
    def __init__(self, schema_version: str = "R19-11"):
        self.namespaces = {
            'ns': 'http://autosar.org/schema/r4.0',
            'xsi': 'http://www.w3.org/2001/XMLSchema-instance'
        }
        self.schema_version = schema_version
        self.schema_cache = {}
        
    def _load_schema(self, schema_file: str):
        """Load and cache XSD schema"""
        if schema_file not in self.schema_cache:
            schema_path = f"/app/data/schemas/{schema_file}"
            if os.path.exists(schema_path):
                schema_doc = etree.parse(schema_path)
                self.schema_cache[schema_file] = etree.XMLSchema(schema_doc)
                print(f"✓ Loaded schema: {schema_file}")
            else:
                print(f"⚠ Schema file not found: {schema_path}")
                self.schema_cache[schema_file] = None
        return self.schema_cache[schema_file]
    
    def validate_arxml(self, file_path: str) -> bool:
        """Validate ARXML against XSD schema"""
        try:
            schema = self._load_schema("AUTOSAR_00048.xsd")
            if schema is None:
                print("Skipping XSD validation - schema not available")
                return True
                
            # Parse ARXML
            parser = etree.XMLParser()
            tree = etree.parse(file_path, parser)
            
            # Validate
            is_valid = schema.validate(tree)
            if not is_valid:
                print("XSD Validation Errors:")
                for error in schema.error_log:
                    print(f"  Line {error.line}: {error.message}")
            else:
                print("✓ XSD validation passed")
                
            return is_valid
            
        except etree.XMLSyntaxError as e:
            print(f"XML Syntax Error: {e}")
            return False
        except Exception as e:
            print(f"Validation error: {e}")
            return False
    
    def parse_arxml(self, file_path: str, validate: bool = True) -> Dict[str, Any]:
        """Parse ARXML file with optional XSD validation"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"ARXML file not found: {file_path}")
        
        # XSD Validation
        if validate:
            if not self.validate_arxml(file_path):
                print("⚠ Proceeding with parsing despite validation errors")
        
        print(f"Parsing ARXML file: {file_path}")
        tree = etree.parse(file_path)
        root = tree.getroot()
        
        # Detect schema version from ARXML
        detected_version = self._detect_schema_version(root)
        print(f"Detected schema version: {detected_version}")
        
        result = {
            'schema_version': detected_version,
            'service_interfaces': self._parse_service_interfaces(root),
            'service_instances': self._parse_service_instances(root),
            'machines': self._parse_machines(root),
            'processes': self._parse_processes(root),
            'function_groups': self._parse_function_groups(root),
            'ports': self._parse_ports(root)
        }
        
        return result
    
    def _detect_schema_version(self, root) -> str:
        """Detect AUTOSAR version from ARXML"""
        try:
            # Check schemaVersion attribute
            schema_version = root.get("{http://autosar.org/schema/r4.0}schemaVersion")
            if schema_version:
                return f"Schema_{schema_version}"
            
            # Fallback: check namespace or other indicators
            for elem in root.iter():
                if "Machine" in elem.tag or "SERVICE-INSTANCE" in elem.tag:
                    return "R19-11"  # Default to our target version
                    
        except Exception as e:
            print(f"Version detection error: {e}")
            
        return "Unknown"
    
    def _parse_service_interfaces(self, root) -> List[ServiceInterface]:
        """Parse Service Interface definitions"""
        interfaces = []
        
        # Tìm tất cả SERVICE-INTERFACE elements
        service_interface_elements = root.xpath(
            "//ns:SERVICE-INTERFACE",
            namespaces=self.namespaces
        )
        
        for elem in service_interface_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                
                interface = ServiceInterface(
                    arxml_path=arxml_path,
                    name=name,
                    service_interface_type="ClientServer"  # Default
                )
                interfaces.append(interface)
                print(f"  Found ServiceInterface: {name}")
            except Exception as e:
                print(f"  Error parsing ServiceInterface: {e}")
                continue
                
        return interfaces
    
    def _parse_service_instances(self, root) -> List[ServiceInstance]:
        """Parse Service Instance deployments"""
        instances = []
        
        service_instance_elements = root.xpath(
            "//ns:SERVICE-INSTANCE",
            namespaces=self.namespaces
        )
        
        for elem in service_instance_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                
                instance = ServiceInstance(
                    arxml_path=arxml_path,
                    name=name,
                    service_interface="",  # Will parse reference
                    instance_id=name  # Using name as ID temporarily
                )
                instances.append(instance)
                print(f"  Found ServiceInstance: {name}")
            except Exception as e:
                print(f"  Error parsing ServiceInstance: {e}")
                continue
                
        return instances
    
    def _parse_machines(self, root) -> List[Machine]:
        """Parse Machine definitions"""
        machines = []
        
        machine_elements = root.xpath(
            "//ns:MACHINE",
            namespaces=self.namespaces
        )
        
        for elem in machine_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                
                machine = Machine(
                    arxml_path=arxml_path,
                    name=name
                )
                machines.append(machine)
                print(f"  Found Machine: {name}")
            except Exception as e:
                print(f"  Error parsing Machine: {e}")
                continue
                
        return machines
    
    def _parse_processes(self, root) -> List[Process]:
        """Parse Process definitions"""
        processes = []
        
        process_elements = root.xpath(
            "//ns:PROCESS",
            namespaces=self.namespaces
        )
        
        for elem in process_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                
                process = Process(
                    arxml_path=arxml_path,
                    name=name
                )
                processes.append(process)
                print(f"  Found Process: {name}")
            except Exception as e:
                print(f"  Error parsing Process: {e}")
                continue
                
        return processes
    
    def _parse_function_groups(self, root) -> List[FunctionGroup]:
        """Parse Function Group definitions"""
        function_groups = []
        
        fg_elements = root.xpath(
            "//ns:FUNCTION-GROUP",
            namespaces=self.namespaces
        )
        
        for elem in fg_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                
                fg = FunctionGroup(
                    arxml_path=arxml_path,
                    name=name
                )
                function_groups.append(fg)
                print(f"  Found FunctionGroup: {name}")
            except Exception as e:
                print(f"  Error parsing FunctionGroup: {e}")
                continue
                
        return function_groups
    
    def _parse_ports(self, root) -> List[Port]:
        """Parse Port definitions - crucial for Communication Service"""
        ports = []
        
        # Tìm P-PORT và R-PORT
        port_elements = root.xpath(
            "//ns:P-PORT | //ns:R-PORT",
            namespaces=self.namespaces
        )
        
        for elem in port_elements:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                
                # Xác định port type
                port_type = "P-PORT" if "P-PORT" in elem.tag else "R-PORT"
                direction = "PROVIDED" if port_type == "P-PORT" else "REQUIRED"
                
                # Tìm service interface reference
                service_interface_ref = None
                interface_elem = elem.find(".//ns:PROVIDED-INTERFACE-REF", namespaces=self.namespaces)
                if interface_elem is None:
                    interface_elem = elem.find(".//ns:REQUIRED-INTERFACE-REF", namespaces=self.namespaces)
                
                if interface_elem is not None:
                    service_interface_ref = interface_elem.text
                
                port = Port(
                    arxml_path=arxml_path,
                    name=name,
                    service_interface=service_interface_ref or "",
                    direction=direction
                )
                ports.append(port)
                print(f"  Found {port_type}: {name} -> {service_interface_ref}")
                
            except Exception as e:
                print(f"  Error parsing Port: {e}")
                continue
                
        return ports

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