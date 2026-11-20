"""
Simulated Cloud Resource Catalog
Defines cloud instance types, CPU/memory capacities, and hourly pricing.
Aligned with research paper: On-Demand pricing = $0.048 per vCPU-hour.
"""

from typing import Dict, Any, List, Optional

INSTANCE_CATALOG: Dict[str, Dict[str, Any]] = {
    "c5.large": {
        "id": "c5.large",
        "name": "c5.large (Compute Optimized)",
        "family": "Compute Optimized",
        "cpu_capacity": 2,       # 2 vCPUs
        "memory_capacity": 4,    # 4 GB RAM
        "hourly_cost": 0.096,    # 2 * $0.048 = $0.096/hr
        "description": "2 vCPU, 4 GiB RAM - Standard microservice worker"
    },
    "c5.xlarge": {
        "id": "c5.xlarge",
        "name": "c5.xlarge (Compute Optimized)",
        "family": "Compute Optimized",
        "cpu_capacity": 4,       # 4 vCPUs
        "memory_capacity": 8,    # 8 GB RAM
        "hourly_cost": 0.192,    # 4 * $0.048 = $0.192/hr
        "description": "4 vCPU, 8 GiB RAM - Standard application node"
    },
    "c5.2xlarge": {
        "id": "c5.2xlarge",
        "name": "c5.2xlarge (Compute Optimized)",
        "family": "Compute Optimized",
        "cpu_capacity": 8,       # 8 vCPUs
        "memory_capacity": 16,   # 16 GB RAM
        "hourly_cost": 0.384,    # 8 * $0.048 = $0.384/hr
        "description": "8 vCPU, 16 GiB RAM - High-performance compute node"
    },
    "c5.4xlarge": {
        "id": "c5.4xlarge",
        "name": "c5.4xlarge (Compute Optimized)",
        "family": "Compute Optimized",
        "cpu_capacity": 16,      # 16 vCPUs
        "memory_capacity": 32,   # 32 GB RAM
        "hourly_cost": 0.768,    # 16 * $0.048 = $0.768/hr
        "description": "16 vCPU, 32 GiB RAM - Heavy analytics / peak worker"
    },
    "m5.large": {
        "id": "m5.large",
        "name": "m5.large (General Purpose)",
        "family": "General Purpose",
        "cpu_capacity": 2,
        "memory_capacity": 8,
        "hourly_cost": 0.096,
        "description": "2 vCPU, 8 GiB RAM - General purpose balanced node"
    },
    "m5.xlarge": {
        "id": "m5.xlarge",
        "name": "m5.xlarge (General Purpose)",
        "family": "General Purpose",
        "cpu_capacity": 4,
        "memory_capacity": 16,
        "hourly_cost": 0.192,
        "description": "4 vCPU, 16 GiB RAM - Memory-intensive web node"
    },
    "small": {
        "id": "small",
        "name": "c5.large (2 vCPU)",
        "family": "Compute Optimized",
        "cpu_capacity": 2,
        "memory_capacity": 4,
        "hourly_cost": 0.096,
        "description": "2 vCPU, 4 GiB RAM"
    },
    "medium": {
        "id": "medium",
        "name": "c5.xlarge (4 vCPU)",
        "family": "Compute Optimized",
        "cpu_capacity": 4,
        "memory_capacity": 8,
        "hourly_cost": 0.192,
        "description": "4 vCPU, 8 GiB RAM"
    },
    "large": {
        "id": "large",
        "name": "c5.2xlarge (8 vCPU)",
        "family": "Compute Optimized",
        "cpu_capacity": 8,
        "memory_capacity": 16,
        "hourly_cost": 0.384,
        "description": "8 vCPU, 16 GiB RAM"
    },
    "xlarge": {
        "id": "xlarge",
        "name": "c5.4xlarge (16 vCPU)",
        "family": "Compute Optimized",
        "cpu_capacity": 16,
        "memory_capacity": 32,
        "hourly_cost": 0.768,
        "description": "16 vCPU, 32 GiB RAM"
    }
}

def get_catalog_list() -> List[Dict[str, Any]]:
    return list(INSTANCE_CATALOG.values())

def get_instance_specs(instance_type: str) -> Optional[Dict[str, Any]]:
    if not instance_type:
        return INSTANCE_CATALOG["c5.xlarge"]
    key = instance_type.lower().strip()
    if key in INSTANCE_CATALOG:
        return INSTANCE_CATALOG[key]
    # Check by ID substring
    for k, v in INSTANCE_CATALOG.items():
        if k in key or key in k:
            return v
    return INSTANCE_CATALOG["c5.xlarge"]
