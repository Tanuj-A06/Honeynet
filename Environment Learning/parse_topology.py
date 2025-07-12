import json

def parse_topology(path="topology.json"):
    with open(path, 'r') as f:
        topology = json.load(f)

    print("\n[+] Parsed Honeypot Topology:\n")
    for host in topology['hosts']:
        name = host['name']
        ip = host['ip']
        service = host['service']
        port = host['port']
        print(f"- {name} | {service.upper()} | Port: {port} | IP: {ip}")

    return topology

def generate_compose_services(topology, output="docker-compose.gen.yml"):
    with open(output, 'w') as f:
        f.write("version: '3'\nservices:\n")
        for host in topology['hosts']:
            name = host['name']
            service = host['service']
            port = host['port']
            f.write(f"  {name}:\n")
            f.write(f"    image: honeypots/{service}\n")
            f.write(f"    ports:\n      - \"{port}:{port}\"\n")
            f.write(f"    networks:\n      - honeynet\n\n")
        f.write("networks:\n  honeynet:\n    driver: bridge\n")

if __name__ == '__main__':
    topo = parse_topology()
    generate_compose_services(topo)