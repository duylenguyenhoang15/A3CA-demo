#!/usr/bin/env python3
"""
A3CA XSD Validation Test Script
Located in /app/data/scripts/test_xsd_validation.py
"""

import sys
import os

# Add src to Python path - CRITICAL for Docker environment
sys.path.insert(0, '/app/src')

def main():
    try:
        from parsers.arxml_parser import ARXMLParser
        
        print("🔧 A3CA XSD Validation Test")
        print("=" * 50)
        
        parser = ARXMLParser(schema_version="R19-11")
        
        # Test files
        test_files = [
            "/app/data/examples/sample.arxml",
            "/app/data/examples/example.arxml"
        ]
        
        for file_path in test_files:
            if os.path.exists(file_path):
                print(f"\n📁 Testing: {os.path.basename(file_path)}")
                print("-" * 30)
                
                try:
                    result = parser.parse_arxml(file_path, validate=True)
                    
                    print("✅ Parse successful!")
                    print(f"   Schema: {result['schema_version']}")
                    print(f"   Interfaces: {len(result['service_interfaces'])}")
                    print(f"   Instances: {len(result['service_instances'])}")
                    print(f"   Machines: {len(result['machines'])}")
                    print(f"   Processes: {len(result['processes'])}")
                    print(f"   Ports: {len(result['ports'])}")
                    print(f"   Function Groups: {len(result['function_groups'])}")
                    
                    if result['ports']:
                        print("\n   Port Details:")
                        for port in result['ports']:
                            print(f"     • {port.name} ({port.direction}) → {port.service_interface}")
                            
                except Exception as e:
                    print(f"❌ Error: {e}")
                    import traceback
                    traceback.print_exc()
                    
            else:
                print(f"⚠ File not found: {file_path}")
                
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please check:")
        print("  1. Docker container is running")
        print("  2. /app/src directory exists")
        print("  3. All Python files are in place")
        return 1
        
    return 0

if __name__ == "__main__":
    sys.exit(main())