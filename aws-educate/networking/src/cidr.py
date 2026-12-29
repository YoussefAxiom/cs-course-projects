"""CIDR arithmetic, on paper: what a block covers, and whether two blocks overlap."""

from __future__ import annotations

import ipaddress
from dataclasses import dataclass


@dataclass(frozen=True)
class Block:
    cidr: str

    def __post_init__(self) -> None:
        # Reject "10.0.1.5/24" the moment it is written: a host address with a
        # network mask is a typo, not a subnet.
        ipaddress.ip_network(self.cidr, strict=True)

    @property
    def network(self) -> ipaddress.IPv4Network:
        return ipaddress.ip_network(self.cidr, strict=True)

    @property
    def first_usable(self) -> str:
        return str(self.network.network_address + 1)

    @property
    def last_usable(self) -> str:
        return str(self.network.broadcast_address - 1)

    @property
    def usable_hosts(self) -> int:
        return max(self.network.num_addresses - 2, 0)

    def overlaps(self, other: "Block") -> bool:
        return self.network.overlaps(other.network)

    def contains(self, other: "Block") -> bool:
        return other.network.subnet_of(self.network)

    def describe(self) -> str:
        return (
            f"{self.cidr:<18} network {self.network.network_address}  "
            f"mask {self.network.netmask}  usable {self.first_usable} - {self.last_usable} "
            f"({self.usable_hosts} hosts)"
        )


def split(block: Block, new_prefix: int) -> list[Block]:
    """Split a block into equal subnets, the way a VPC is divided by hand."""
    if new_prefix <= block.network.prefixlen:
        raise ValueError("the new prefix must be longer than the block's own prefix")
    if new_prefix > 30:
        raise ValueError("a subnet longer than /30 has no room for hosts")
    return [Block(str(subnet)) for subnet in block.network.subnets(new_prefix=new_prefix)]
