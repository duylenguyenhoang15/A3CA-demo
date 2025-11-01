import os
from lxml import etree
from typing import List, Optional, Dict, Any
from models.machine import *

class MachineParser:
    def __init__(self):
        self.namespaces = {
            'ns': 'http://autosar.org/schema/r4.0',
            'xsi': 'http://www.w3.org/2001/XMLSchema-instance'
        }

    def parse_machine(self, file_path: str) -> Dict[str, Any]:
        """Parse machine configuration from ARXML file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"ARXML file not found: {file_path}")

        print(f"Parsing machine from: {file_path}")
        tree = etree.parse(file_path)
        root = tree.getroot()

        result = {
            'machines': self._parse_machines(root),
            'machine_designs': self._parse_machine_designs(root),
            'network_endpoints': self._parse_network_endpoints(root),
            'ethernet_clusters': self._parse_ethernet_clusters(root),
            'mode_declarations': self._parse_mode_declarations(root)
        }

        return result

    def _parse_machines(self, root) -> List[Machine]:
        """Parse machine definitions"""
        machines = []

        machine_elems = root.findall(".//ns:MACHINE", self.namespaces)
        for elem in machine_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)
                machine_design_ref = elem.findtext("ns:MACHINE-DESIGN-REF", namespaces=self.namespaces, default="")
                
                # Parse default timeout
                timeout_elem = elem.find(".//ns:EXIT-TIMEOUT-VALUE", self.namespaces)
                default_timeout = float(timeout_elem.text) if timeout_elem is not None else 0.0

                # Parse grant references
                grant_refs = []
                grant_ref_elems = elem.findall(".//ns:GRANT-REF", self.namespaces)
                for grant_ref in grant_ref_elems:
                    grant_refs.append(grant_ref.text)

                # Parse function groups
                function_groups = []
                fg_elems = elem.findall(".//ns:MODE-DECLARATION-GROUP-PROTOTYPE", self.namespaces)
                for fg_elem in fg_elems:
                    fg_name = fg_elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                    fg_type = fg_elem.findtext("ns:TYPE-TREF", namespaces=self.namespaces, default="")
                    function_groups.append({"name": fg_name, "type": fg_type})

                machine = Machine(
                    arxml_path=arxml_path,
                    name=name,
                    machine_design_ref=machine_design_ref,
                    default_timeout=default_timeout,
                    grant_references=grant_refs,
                    function_groups=function_groups,
                    network_endpoints=[]  # Will be populated separately
                )
                machines.append(machine)
                print(f"  Found Machine: {name} with {len(grant_refs)} grant references")

            except Exception as e:
                print(f"  Error parsing machine: {e}")
                continue

        return machines

    def _parse_machine_designs(self, root) -> List[MachineDesign]:
        """Parse machine design configurations"""
        machine_designs = []

        design_elems = root.findall(".//ns:MACHINE-DESIGN", self.namespaces)
        for elem in design_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)

                # Parse communication connectors
                connectors = []
                connector_elems = elem.findall(".//ns:ETHERNET-COMMUNICATION-CONNECTOR", self.namespaces)
                for conn_elem in connector_elems:
                    conn_name = conn_elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                    connectors.append({"name": conn_name, "type": "ETHERNET"})

                # Parse service discovery config
                sd_config = {}
                sd_elem = elem.find(".//ns:SOMEIP-SERVICE-DISCOVERY", self.namespaces)
                if sd_elem is not None:
                    sd_port = sd_elem.findtext("ns:SOMEIP-SERVICE-DISCOVERY-PORT", namespaces=self.namespaces)
                    sd_config = {"port": int(sd_port) if sd_port else 0}

                machine_design = MachineDesign(
                    arxml_path=arxml_path,
                    name=name,
                    communication_connectors=connectors,
                    service_discovery_config=sd_config
                )
                machine_designs.append(machine_design)
                print(f"  Found Machine Design: {name}")

            except Exception as e:
                print(f"  Error parsing machine design: {e}")
                continue

        return machine_designs

    def _parse_network_endpoints(self, root) -> List[NetworkEndpoint]:
        """Parse network endpoint configurations"""
        endpoints = []

        endpoint_elems = root.findall(".//ns:NETWORK-ENDPOINT", self.namespaces)
        for elem in endpoint_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)

                # Parse IPv4 configuration
                ipv4_config = elem.find(".//ns:IPV-4-CONFIGURATION", self.namespaces)
                if ipv4_config is not None:
                    ip_address = ipv4_config.findtext("ns:IPV-4-ADDRESS", namespaces=self.namespaces, default="")
                    gateway = ipv4_config.findtext("ns:DEFAULT-GATEWAY", namespaces=self.namespaces)
                    netmask = ipv4_config.findtext("ns:NETWORK-MASK", namespaces=self.namespaces)

                    endpoint = NetworkEndpoint(
                        arxml_path=arxml_path,
                        name=name,
                        ipv4_address=ip_address,
                        default_gateway=gateway,
                        network_mask=netmask
                    )
                    endpoints.append(endpoint)
                    print(f"  Found Network Endpoint: {name} -> {ip_address}")

            except Exception as e:
                print(f"  Error parsing network endpoint: {e}")
                continue

        return endpoints

    def _parse_ethernet_clusters(self, root) -> List[EthernetCluster]:
        """Parse Ethernet cluster configurations"""
        clusters = []

        cluster_elems = root.findall(".//ns:ETHERNET-CLUSTER", self.namespaces)
        for elem in cluster_elems:
            try:
                name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                arxml_path = self._get_element_path(elem)

                # Parse physical channels
                physical_channels = []
                channel_elems = elem.findall(".//ns:ETHERNET-PHYSICAL-CHANNEL", self.namespaces)
                for channel_elem in channel_elems:
                    channel_name = channel_elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                    physical_channels.append({"name": channel_name})

                # Parse protocol name
                protocol_elem = elem.find(".//ns:PROTOCOL-NAME", self.namespaces)
                protocol_name = protocol_elem.text if protocol_elem is not None else ""

                cluster = EthernetCluster(
                    arxml_path=arxml_path,
                    name=name,
                    physical_channels=physical_channels,
                    protocol_name=protocol_name
                )
                clusters.append(cluster)
                print(f"  Found Ethernet Cluster: {name}")

            except Exception as e:
                print(f"  Error parsing ethernet cluster: {e}")
                continue

        return clusters

    def _parse_mode_declarations(self, root) -> List[Dict[str, Any]]:
        """Parse mode declarations (machine states)"""
        mode_declarations = []

        mode_group_elems = root.findall(".//ns:MODE-DECLARATION-GROUP", self.namespaces)
        for elem in mode_group_elems:
            try:
                group_name = elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                
                modes = []
                mode_elems = elem.findall(".//ns:MODE-DECLARATION", self.namespaces)
                for mode_elem in mode_elems:
                    mode_name = mode_elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default="")
                    modes.append(mode_name)

                mode_declarations.append({
                    "group": group_name,
                    "modes": modes
                })
                print(f"  Found Mode Declaration Group: {group_name} with {len(modes)} modes")

            except Exception as e:
                print(f"  Error parsing mode declarations: {e}")
                continue

        return mode_declarations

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