# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import Dict, List, Set


class DAG:
    def __init__(self) -> None:
        self.edges: Dict[str, List[str]] = {}

    def add_dependency(self, node: str, depends_on: List[str]) -> None:
        self.edges.setdefault(node, [])
        for parent in depends_on:
            self.edges.setdefault(parent, [])
            if node not in self.edges[parent]:
                self.edges[parent].append(node)

    def order(self) -> List[str]:
        visited: Set[str] = set()
        result: List[str] = []

        def visit(node: str) -> None:
            if node in visited:
                return
            visited.add(node)
            for child in self.edges.get(node, []):
                visit(child)
            result.append(node)

        for n in list(self.edges.keys()):
            visit(n)
        result.reverse()
        return result
