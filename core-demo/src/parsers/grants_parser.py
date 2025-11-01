import os
from lxml import etree
from typing import List, Optional, Dict, Any
from models.grants import *

class GrantsParser:
    def __init__(self):
        self.namespaces = {
            'ns': 'http://autosar.org/schema/r4.0',
            'xsi': 'http://www.w3.org/2001/XMLSchema-instance'
        }

    def parse_grants(self, file_path: str) -> Dict[str, Any]:
        """Parse grants from ARXML file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"ARXML file not found: {file_path}")

        print(f"Parsing grants from: {file_path}")
        tree = etree.parse(file_path)
        root = tree.getroot()

        result = {
            'grant_designs': self._parse_grant_designs(root),
            'event_grants': self._parse_event_grants(root),
            'field_grants': self._parse_field_grants(root),
            'method_grants': self._parse_method_grants(root)
        }

        return result

    def _parse_grant_designs(self, root) -> List[GrantDesign]:
        """Parse grant designs (templates)"""
        grant_designs = []

        # Parse COM-EVENT-GRANT-DESIGN
        event_design_elems = root.findall(".//ns:COM-EVENT-GRANT-DESIGN", self.namespaces)
        for elem in event_design_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                process_ref = elem.findtext("ns:PROCESS-DESIGN-REF", namespaces=self.namespaces, default="")
                
                # Get target event reference
                event_ref_elem = elem.find(".//ns:TARGET-EVENT-REF", self.namespaces)
                target_ref = event_ref_elem.text if event_ref_elem is not None else ""

                grant_design = GrantDesign(
                    arxml_path=arxml_path,
                    name=name,
                    process_design_ref=process_ref,
                    target_element_ref=target_ref
                )
                grant_designs.append(grant_design)
                print(f"  Found Event Grant Design: {name}")
            except Exception as e:
                print(f"  Error parsing event grant design: {e}")
                continue

        # Parse COM-FIELD-GRANT-DESIGN
        field_design_elems = root.findall(".//ns:COM-FIELD-GRANT-DESIGN", self.namespaces)
        for elem in field_design_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                process_ref = elem.findtext("ns:PROCESS-DESIGN-REF", namespaces=self.namespaces, default="")
                role = elem.findtext("ns:ROLE", namespaces=self.namespaces, default="")
                
                # Get target field reference
                field_ref_elem = elem.find(".//ns:TARGET-FIELD-REF", self.namespaces)
                target_ref = field_ref_elem.text if field_ref_elem is not None else ""

                grant_design = GrantDesign(
                    arxml_path=arxml_path,
                    name=name,
                    process_design_ref=process_ref,
                    target_element_ref=target_ref,
                    role=role
                )
                grant_designs.append(grant_design)
                print(f"  Found Field Grant Design: {name} (Role: {role})")
            except Exception as e:
                print(f"  Error parsing field grant design: {e}")
                continue

        # Parse COM-METHOD-GRANT-DESIGN
        method_design_elems = root.findall(".//ns:COM-METHOD-GRANT-DESIGN", self.namespaces)
        for elem in method_design_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                process_ref = elem.findtext("ns:PROCESS-DESIGN-REF", namespaces=self.namespaces, default="")
                
                # Get target method reference
                method_ref_elem = elem.find(".//ns:TARGET-METHOD-REF", self.namespaces)
                target_ref = method_ref_elem.text if method_ref_elem is not None else ""

                grant_design = GrantDesign(
                    arxml_path=arxml_path,
                    name=name,
                    process_design_ref=process_ref,
                    target_element_ref=target_ref
                )
                grant_designs.append(grant_design)
                print(f"  Found Method Grant Design: {name}")
            except Exception as e:
                print(f"  Error parsing method grant design: {e}")
                continue

        return grant_designs

    def _parse_event_grants(self, root) -> List[EventGrant]:
        """Parse event grants (actual deployments)"""
        event_grants = []

        event_grant_elems = root.findall(".//ns:COM-EVENT-GRANT", self.namespaces)
        for elem in event_grant_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                design_ref = elem.findtext("ns:DESIGN-REF", namespaces=self.namespaces, default="")
                service_deployment_ref = elem.findtext("ns:SERVICE-DEPLOYMENT-REF", namespaces=self.namespaces, default="")
                service_instance_ref = elem.findtext("ns:SERVICE-INSTANCE-REF", namespaces=self.namespaces, default="")

                event_grant = EventGrant(
                    arxml_path=arxml_path,
                    name=name,
                    design_ref=design_ref,
                    service_deployment_ref=service_deployment_ref,
                    service_instance_ref=service_instance_ref
                )
                event_grants.append(event_grant)
                print(f"  Found Event Grant: {name}")
            except Exception as e:
                print(f"  Error parsing event grant: {e}")
                continue

        return event_grants

    def _parse_field_grants(self, root) -> List[FieldGrant]:
        """Parse field grants (actual deployments)"""
        field_grants = []

        field_grant_elems = root.findall(".//ns:COM-FIELD-GRANT", self.namespaces)
        for elem in field_grant_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                design_ref = elem.findtext("ns:DESIGN-REF", namespaces=self.namespaces, default="")
                service_deployment_ref = elem.findtext("ns:SERVICE-DEPLOYMENT-REF", namespaces=self.namespaces, default="")
                service_instance_ref = elem.findtext("ns:SERVICE-INSTANCE-REF", namespaces=self.namespaces, default="")
                role = elem.findtext("ns:ROLE", namespaces=self.namespaces, default="")

                field_grant = FieldGrant(
                    arxml_path=arxml_path,
                    name=name,
                    design_ref=design_ref,
                    service_deployment_ref=service_deployment_ref,
                    service_instance_ref=service_instance_ref,
                    role=role
                )
                field_grants.append(field_grant)
                print(f"  Found Field Grant: {name} (Role: {role})")
            except Exception as e:
                print(f"  Error parsing field grant: {e}")
                continue

        return field_grants

    def _parse_method_grants(self, root) -> List[MethodGrant]:
        """Parse method grants (actual deployments)"""
        method_grants = []

        method_grant_elems = root.findall(".//ns:COM-METHOD-GRANT", self.namespaces)
        for elem in method_grant_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                design_ref = elem.findtext("ns:DESIGN-REF", namespaces=self.namespaces, default="")
                service_deployment_ref = elem.findtext("ns:SERVICE-DEPLOYMENT-REF", namespaces=self.namespaces, default="")
                service_instance_ref = elem.findtext("ns:SERVICE-INSTANCE-REF", namespaces=self.namespaces, default="")

                method_grant = MethodGrant(
                    arxml_path=arxml_path,
                    name=name,
                    design_ref=design_ref,
                    service_deployment_ref=service_deployment_ref,
                    service_instance_ref=service_instance_ref
                )
                method_grants.append(method_grant)
                print(f"  Found Method Grant: {name}")
            except Exception as e:
                print(f"  Error parsing method grant: {e}")
                continue

        return method_grants

    def _get_element_path(self, element) -> str:
        """Generate approximate XPath for an element"""
        path_parts = []
        current = element
        while current is not None:
            tag = etree.QName(current.tag).localname
            name_elem = current.find(".//ns:SHORT-NAME", self.namespaces)
            name = name_elem.text if name_elem is not None else "unknown"
            path_parts.append(f"{tag}[@name='{name}']")
            current = current.getparent()

        return "/" + "/".join(reversed(path_parts))