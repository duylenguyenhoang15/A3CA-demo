import os
import glob
from typing import List, Dict, Any
from .application_parser import ApplicationParser

class SystemParser:
    def __init__(self):
        self.app_parser = ApplicationParser()
        
    def parse_entire_system(self, base_path: str) -> Dict[str, Any]:
        """Parse entire system from multiple ARXML files"""
        system_data = {
            'applications': {},
            'service_relationships': [],
            'machine_deployments': [],
            'communication_matrix': []
        }
        
        # Tìm tất cả file ARXML trong thư mục applications
        app_pattern = os.path.join(base_path, "IAMApp*/IAMApp*.arxml")
        app_files = glob.glob(app_pattern)
        
        print(f"Found {len(app_files)} application files")
        
        for app_file in app_files:
            app_name = os.path.basename(os.path.dirname(app_file))
            print(f"\n📱 Parsing {app_name} from {app_file}")
            
            try:
                result = self.app_parser.parse_application(app_file)
                system_data['applications'][app_name] = result
                
                # Extract service relationships
                self._extract_service_relationships(system_data, app_name, result)
                # Extract machine deployments
                self._extract_machine_deployments(system_data, app_name, result)
                # Extract communication matrix
                self._extract_communication_matrix(system_data, app_name, result)
                
            except Exception as e:
                print(f"❌ Error parsing {app_file}: {e}")
                continue
                
        return system_data
    
    def _extract_service_relationships(self, system_data: Dict, app_name: str, app_data: Dict):
        """Extract service provider-consumer relationships"""
        deployment = app_data['service_deployment']
        
        # Provided Services
        for provided_instance in deployment.provided_service_instances:
            relationship = {
                'provider_app': app_name,
                'service_interface': provided_instance.service_interface_deployment_ref,
                'instance_id': provided_instance.service_instance_id,
                'type': 'PROVIDED',
                'methods': [prop.name for prop in provided_instance.method_props],
                'events': [prop.name for prop in provided_instance.event_props]
            }
            system_data['service_relationships'].append(relationship)
            
        # Required Services
        for required_instance in deployment.required_service_instances:
            relationship = {
                'consumer_app': app_name,
                'service_interface': required_instance.service_interface_deployment_ref,
                'instance_id': required_instance.required_service_instance_id,
                'type': 'REQUIRED',
                'methods': [prop.name for prop in required_instance.method_request_props]
            }
            system_data['service_relationships'].append(relationship)
    
    def _extract_machine_deployments(self, system_data: Dict, app_name: str, app_data: Dict):
        """Extract machine deployment information"""
        app = app_data['application']
        
        if app.machine_mapping:
            deployment = {
                'application': app_name,
                'process': app.process.name if app.process else '',
                'machine': app.machine_mapping.machine_ref,
                'startup_priority': app.startup_config.scheduling_priority if app.startup_config else 0
            }
            system_data['machine_deployments'].append(deployment)
    
    def _extract_communication_matrix(self, system_data: Dict, app_name: str, app_data: Dict):
        """Extract communication matrix between applications"""
        deployment = app_data['service_deployment']
        
        # Service Instance to Machine Mappings
        for mapping in deployment.service_instance_to_machine_mappings:
            for instance_ref in mapping.service_instance_refs:
                # Extract instance ID from reference
                instance_id = self._extract_instance_id(instance_ref)
                comm_entry = {
                    'application': app_name,
                    'service_instance': instance_ref,
                    'instance_id': instance_id,
                    'udp_port': mapping.udp_port,
                    'communication_connector': mapping.communication_connector_ref
                }
                system_data['communication_matrix'].append(comm_entry)
    
    def _extract_instance_id(self, instance_ref: str) -> int:
        """Extract instance ID from service instance reference"""
        try:
            # Reference format: /autoever/Service/IAMService01/IAMApp01_IAMService01_Ins1_Provided_Instance
            if 'Ins1' in instance_ref:
                return 1
            elif 'Ins2' in instance_ref:
                return 2
            elif 'Ins3' in instance_ref:
                return 3
            return 0
        except:
            return 0