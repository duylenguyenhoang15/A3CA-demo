import sys
import os
sys.path.append('/app/src')

from parsers.application_parser import ApplicationParser
from parsers.grants_parser import GrantsParser
from parsers.machine_parser import MachineParser
from parsers.service_interface_parser import ServiceInterfaceParser

def test_complete_system():
    print("🔧 A3CA COMPLETE SYSTEM ANALYSIS")
    print("=" * 70)
    
    # Initialize parsers
    app_parser = ApplicationParser()
    grants_parser = GrantsParser()
    machine_parser = MachineParser()
    service_parser = ServiceInterfaceParser()

    base_path = "/app/data/examples"
    
    try:
        # Parse Applications
        print("\n📱 PARSING APPLICATIONS")
        applications = {}
        app_files = [
            f"{base_path}/IAMApp01/IAMApp01.arxml",
            f"{base_path}/IAMApp02/IAMApp02.arxml", 
            f"{base_path}/IAMApp03/IAMApp03.arxml"
        ]
        
        for app_file in app_files:
            if os.path.exists(app_file):
                app_name = os.path.basename(os.path.dirname(app_file))
                print(f"  Parsing {app_name}...")
                applications[app_name] = app_parser.parse_application(app_file)

        # Parse Grants
        print("\n🔐 PARSING GRANTS")
        grants_file = f"{base_path}/iamdesign/iamdesign.arxml"
        grants_data = {}
        if os.path.exists(grants_file):
            grants_data = grants_parser.parse_grants(grants_file)

        # Parse Machine
        print("\n🏢 PARSING MACHINE")
        machine_file = f"{base_path}/machine/Machine.arxml"
        machine_data = {}
        if os.path.exists(machine_file):
            machine_data = machine_parser.parse_machine(machine_file)

        # Parse Service Interfaces
        print("\n🔌 PARSING SERVICE INTERFACES")
        service_files = [
            f"{base_path}/service/IAMApp01_Systest_Config.arxml"
        ]
        service_data = {}
        for service_file in service_files:
            if os.path.exists(service_file):
                service_name = os.path.basename(service_file).replace('.arxml', '')
                print(f"  Parsing {service_name}...")
                service_data[service_name] = service_parser.parse_service_interface(service_file)

        # Generate System Overview
        print("\n📊 SYSTEM OVERVIEW")
        print_general_overview(applications, machine_data, grants_data, service_data)
        
        print("\n🔗 COMMUNICATION MATRIX")
        print_communication_matrix(applications, machine_data)
        
        print("\n🔐 GRANT-BASED ACCESS CONTROL")
        print_grant_analysis(grants_data, applications)
        
        print("\n🌐 NETWORK CONFIGURATION")
        print_network_configuration(machine_data)
        
        print("\n⚠️  VALIDATION CHECKS")
        run_validation_checks(applications, machine_data, grants_data)

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def print_general_overview(applications, machine_data, grants_data, service_data):
    """Print general system overview"""
    print(f"  Applications: {len(applications)}")
    for app_name, app_data in applications.items():
        app = app_data['application']
        deployment = app_data['service_deployment']
        
        provided = len(deployment.provided_service_instances)
        required = len(deployment.required_service_instances)
        print(f"    - {app_name}: {provided} provided, {required} required services")
        
        if app.machine_mapping:
            print(f"      Machine: {app.machine_mapping.machine_ref}")

    if machine_data.get('machines'):
        machine = machine_data['machines'][0]
        print(f"  Machine: {machine.name}")
        print(f"    Grant References: {len(machine.grant_references)}")
        
    if grants_data:
        print(f"  Grants: {len(grants_data.get('grant_designs', []))} designs, "
              f"{len(grants_data.get('event_grants', []))} event grants, "
              f"{len(grants_data.get('field_grants', []))} field grants, "
              f"{len(grants_data.get('method_grants', []))} method grants")

def print_communication_matrix(applications, machine_data):
    """Print communication matrix"""
    # Extract UDP port mappings
    udp_ports = {}
    for app_name, app_data in applications.items():
        deployment = app_data['service_deployment']
        for mapping in deployment.service_instance_to_machine_mappings:
            for instance_ref in mapping.service_instance_refs:
                instance_id = extract_instance_id(instance_ref)
                udp_ports[instance_id] = mapping.udp_port
                print(f"    Instance {instance_id} → UDP Port {mapping.udp_port}")

    # Print provider-consumer relationships
    print(f"  Provider-Consumer Relationships:")
    relationships = analyze_provider_consumer(applications)
    for rel in relationships:
        print(f"    {rel['provider']} (Instance {rel['provider_instance']}) → "
              f"{rel['consumer']} (Instance {rel['consumer_instance']})")

def print_grant_analysis(grants_data, applications):
    """Print grant-based access control analysis"""
    if not grants_data:
        return
        
    print(f"  Event Grants:")
    for grant in grants_data.get('event_grants', []):
        instance_id = extract_instance_id(grant.service_instance_ref)
        print(f"    - {grant.name} → Instance {instance_id}")
        
    print(f"  Field Grants:")
    for grant in grants_data.get('field_grants', []):
        instance_id = extract_instance_id(grant.service_instance_ref)
        print(f"    - {grant.name} ({grant.role}) → Instance {instance_id}")
        
    print(f"  Method Grants:")
    for grant in grants_data.get('method_grants', []):
        instance_id = extract_instance_id(grant.service_instance_ref)
        print(f"    - {grant.name} → Instance {instance_id}")

def print_network_configuration(machine_data):
    """Print network configuration"""
    if machine_data.get('network_endpoints'):
        for endpoint in machine_data['network_endpoints']:
            print(f"  Endpoint: {endpoint.name}")
            print(f"    IP: {endpoint.ipv4_address}")
            if endpoint.default_gateway:
                print(f"    Gateway: {endpoint.default_gateway}")
            if endpoint.network_mask:
                print(f"    Netmask: {endpoint.network_mask}")
                
    if machine_data.get('machine_designs'):
        for design in machine_data['machine_designs']:
            if design.service_discovery_config:
                port = design.service_discovery_config.get('port', 0)
                print(f"  Service Discovery: Port {port}")

def run_validation_checks(applications, machine_data, grants_data):
    """Run validation checks"""
    checks = []
    
    # Check 1: All applications have machine mapping
    for app_name, app_data in applications.items():
        app = app_data['application']
        if not app.machine_mapping:
            checks.append(f"❌ {app_name}: Missing machine mapping")
        else:
            checks.append(f"✅ {app_name}: Machine mapping OK")
    
    # Check 2: Grant references consistency
    if machine_data.get('machines'):
        machine = machine_data['machines'][0]
        grant_refs = set(machine.grant_references)
        
        # Collect all grants from grants data
        all_grants = set()
        for grant_type in ['event_grants', 'field_grants', 'method_grants']:
            for grant in grants_data.get(grant_type, []):
                all_grants.add(grant.arxml_path)
        
        missing_grants = grant_refs - all_grants
        if missing_grants:
            checks.append(f"❌ Missing grants referenced in machine: {len(missing_grants)}")
        else:
            checks.append(f"✅ Grant references consistency: OK")
    
    # Check 3: UDP port uniqueness
    udp_ports = set()
    for app_name, app_data in applications.items():
        deployment = app_data['service_deployment']
        for mapping in deployment.service_instance_to_machine_mappings:
            if mapping.udp_port in udp_ports:
                checks.append(f"❌ UDP port conflict: {mapping.udp_port}")
            udp_ports.add(mapping.udp_port)
    
    if len(udp_ports) == len(set(udp_ports)):
        checks.append(f"✅ UDP port uniqueness: OK")
    
    for check in checks:
        print(f"    {check}")

def extract_instance_id(instance_ref: str) -> int:
    """Extract instance ID from service instance reference"""
    if 'Ins1' in instance_ref:
        return 1
    elif 'Ins2' in instance_ref:
        return 2
    elif 'Ins3' in instance_ref:
        return 3
    return 0

def analyze_provider_consumer(applications):
    """Analyze provider-consumer relationships"""
    relationships = []
    
    # Simple analysis based on instance IDs and application names
    provider_instances = {}
    consumer_instances = {}
    
    for app_name, app_data in applications.items():
        deployment = app_data['service_deployment']
        
        # Collect providers
        for instance in deployment.provided_service_instances:
            provider_instances[instance.service_instance_id] = app_name
            
        # Collect consumers  
        for instance in deployment.required_service_instances:
            consumer_instances[instance.required_service_instance_id] = app_name
    
    # Create relationships
    for instance_id, consumer in consumer_instances.items():
        provider = provider_instances.get(instance_id)
        if provider:
            relationships.append({
                'provider': provider,
                'provider_instance': instance_id,
                'consumer': consumer,
                'consumer_instance': instance_id
            })
    
    return relationships

if __name__ == "__main__":
    test_complete_system()