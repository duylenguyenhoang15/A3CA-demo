def _parse_required_service_instances(self, root) -> List[RequiredServiceInstance]:
    """Parse Required Service Instances"""
    required_instances = []
    
    required_instance_elems = root.findall(".//ns:REQUIRED-SOMEIP-SERVICE-INSTANCE", self.namespaces)
    for elem in required_instance_elems:
        try:
            # Parse Method Request Properties
            method_request_props = []
            for method_elem in elem.findall(".//ns:SOMEIP-METHOD-PROPS", self.namespaces):
                method_ref = method_elem.findtext("ns:METHOD-REF", namespaces=self.namespaces, default="")
                method_request_props.append(ServiceMethodProps(
                    arxml_path=self._get_element_path(method_elem),
                    name=method_ref.split('/')[-1] if method_ref else "",
                    method_ref=method_ref
                ))

            # Parse Required Event Groups
            required_event_groups = []
            for group_elem in elem.findall(".//ns:SOMEIP-REQUIRED-EVENT-GROUP", self.namespaces):
                event_group = RequiredEventGroup(
                    arxml_path=self._get_element_path(group_elem),
                    name=group_elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default=""),
                    event_group_ref=group_elem.findtext("ns:EVENT-GROUP-REF", namespaces=self.namespaces, default=""),
                    sd_client_timing_config_ref=group_elem.findtext("ns:SD-CLIENT-EVENT-GROUP-TIMING-CONFIG-REF", namespaces=self.namespaces, default="")
                )
                required_event_groups.append(event_group)

            required_instance = RequiredServiceInstance(
                arxml_path=self._get_element_path(elem),
                name=elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default=""),
                service_interface_deployment_ref=elem.findtext("ns:SERVICE-INTERFACE-DEPLOYMENT-REF", namespaces=self.namespaces, default=""),
                method_request_props=method_request_props,
                required_event_groups=required_event_groups,
                required_minor_version=int(elem.findtext("ns:REQUIRED-MINOR-VERSION", namespaces=self.namespaces, default="0")),
                required_service_instance_id=int(elem.findtext("ns:REQUIRED-SERVICE-INSTANCE-ID", namespaces=self.namespaces, default="0")),
                version_driven_find_behavior=elem.findtext("ns:VERSION-DRIVEN-FIND-BEHAVIOR", namespaces=self.namespaces, default="")
            )
            required_instances.append(required_instance)
            print(f"  Found Required Service Instance: {required_instance.name} (ID: {required_instance.required_service_instance_id})")
            
        except Exception as e:
            print(f"  Error parsing required service instance: {e}")
            continue
            
    return required_instances

def _parse_timing_configs(self, root) -> List[ServiceTimingConfig]:
    """Parse Service Timing Configurations"""
    timing_configs = []
    
    timing_elems = root.findall(".//ns:SOMEIP-SD-CLIENT-EVENT-GROUP-TIMING-CONFIG", self.namespaces)
    for elem in timing_elems:
        try:
            delay_elem = elem.find(".//ns:REQUEST-RESPONSE-DELAY", self.namespaces)
            min_delay = delay_elem.findtext("ns:MIN-VALUE", namespaces=self.namespaces, default="0.0") if delay_elem else "0.0"
            max_delay = delay_elem.findtext("ns:MAX-VALUE", namespaces=self.namespaces, default="0.0") if delay_elem else "0.0"
            
            timing_config = ServiceTimingConfig(
                arxml_path=self._get_element_path(elem),
                name=elem.findtext("ns:SHORT-NAME", namespaces=self.namespaces, default=""),
                request_response_delay_min=float(min_delay),
                request_response_delay_max=float(max_delay),
                subscribe_retry_delay=float(elem.findtext("ns:SUBSCRIBE-EVENTGROUP-RETRY-DELAY", namespaces=self.namespaces, default="0.0")),
                subscribe_retry_max=int(elem.findtext("ns:SUBSCRIBE-EVENTGROUP-RETRY-MAX", namespaces=self.namespaces, default="0")),
                time_to_live=int(elem.findtext("ns:TIME-TO-LIVE", namespaces=self.namespaces, default="0"))
            )
            timing_configs.append(timing_config)
            print(f"  Found Timing Config: {timing_config.name}")
            
        except Exception as e:
            print(f"  Error parsing timing config: {e}")
            continue
            
    return timing_configs