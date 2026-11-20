"""simulation package – workload generators and resource allocators."""
from .workload_generator import generate_azure_trace, generate_synthetic
from .resource_allocator import CloudResourceAllocator

__all__ = [
    "generate_azure_trace",
    "generate_synthetic",
    "CloudResourceAllocator",
]
