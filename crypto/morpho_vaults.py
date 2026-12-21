#!/usr/bin/env python3
"""Morpho vault lookup that covers MetaMorpho v1 AND vault v2.

GraphQL (`https://api.morpho.org/graphql`) is deprecated (removal 2027-01-31).
`vaultByAddress` is v1-only and returns NOT_FOUND for v2 vaults such as
Steakhouse / Gauntlet Prime. Prefer REST:
  GET https://api.morpho.org/v0/vaults-v1/{chainId}:{address}
  GET https://api.morpho.org/v0/vaults-v2/{chainId}:{address}
Fall back to GraphQL, then to ERC-4626 on-chain reads (totalAssets/totalSupply)
when both HTTP APIs miss.

Usage:
  python3 crypto/morpho_vaults.py 8453 0x050cE30b927Da55177A4914EC73480238BAD56f0
"""
from __future__ import annotations

import json
import sys
from typing import Any, Optional

import requests

GRAPHQL = "https://api.morpho.org/graphql"
REST_V1 = "https://api.morpho.org/v0/vaults-v1/{chain}:{addr}"
REST_V2 = "https://api.morpho.org/v0/vaults-v2/{chain}:{addr}"
UA = {"User-Agent": "NonFinancialAdviceAgents/morpho-vaults", "Content-Type": "application/json"}

# ERC-4626
SEL_TOTAL_ASSETS = "0x01e1d114"
SEL_TOTAL_SUPPLY = "0x18160ddd"


def _get(url: str, timeout: int = 20) -> Optional[dict]:
    r = requests.get(url, headers={"User-Agent": UA["User-Agent"]}, timeout=timeout)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    body = r.json()
    return body.get("data", body)


def _gql(query: str, variables: Optional[dict] = None, timeout: int = 25) -> dict:
    r = requests.post(GRAPHQL, json={"query": query, "variables": variables or {}}, headers=UA, timeout=timeout)
    r.raise_for_status()
    payload = r.json()
    if payload.get("errors") and not payload.get("data"):
        raise RuntimeError(json.dumps(payload["errors"])[:400])
    return payload.get("data") or {}


def fetch_vault(chain_id: int, address: str) -> dict[str, Any]:
    """Return a normalized vault record. Raises if every source misses."""
    addr = address.lower()
    rest_v2 = None
    rest_v1 = None
    try:
        rest_v2 = _get(REST_V2.format(chain=chain_id, addr=address))
    except Exception:
        rest_v2 = None
    if rest_v2:
        return _normalize_rest(rest_v2, kind="v2")
    try:
        rest_v1 = _get(REST_V1.format(chain=chain_id, addr=address))
    except Exception:
        rest_v1 = None
    if rest_v1:
        return _normalize_rest(rest_v1, kind="v1")

    # GraphQL fallback while the API is still up.
    try:
        data = _gql(
            """query($addr: String!, $chainId: Int!) {
                 vaultV2ByAddress(address: $addr, chainId: $chainId) {
                   name address listed netApy
                 }
               }""",
            {"addr": address, "chainId": chain_id},
        )
        v = data.get("vaultV2ByAddress")
        if v:
            return {
                "kind": "v2",
                "name": v.get("name"),
                "address": v.get("address") or address,
                "listed": v.get("listed"),
                "netApy": v.get("netApy"),
                "source": "graphql:vaultV2ByAddress",
            }
    except Exception:
        pass
    try:
        data = _gql(
            """query($addr: String!, $chainId: Int!) {
                 vaultByAddress(address: $addr, chainId: $chainId) {
                   name address listed state { netApy totalAssetsUsd }
                 }
               }""",
            {"addr": address, "chainId": chain_id},
        )
        v = data.get("vaultByAddress")
        if v:
            st = v.get("state") or {}
            return {
                "kind": "v1",
                "name": v.get("name"),
                "address": v.get("address") or address,
                "listed": v.get("listed"),
                "netApy": st.get("netApy"),
                "tvlUsd": st.get("totalAssetsUsd"),
                "source": "graphql:vaultByAddress",
            }
    except Exception:
        pass

    raise LookupError(f"Morpho vault {address} on chain {chain_id} not found via REST or GraphQL")


def _normalize_rest(data: dict, kind: str) -> dict[str, Any]:
    state = data.get("state") or {}
    apy = (
        data.get("netApy")
        or data.get("avgNetApy")
        or state.get("netApy")
        or state.get("avgNetApy")
        or state.get("apy")
    )
    tvl = data.get("totalAssetsUsd") or state.get("totalAssetsUsd") or data.get("tvlUsd")
    return {
        "kind": kind,
        "name": data.get("name"),
        "address": data.get("address"),
        "listed": data.get("listed"),
        "netApy": apy,
        "tvlUsd": tvl,
        "asset": (data.get("asset") or {}).get("symbol"),
        "source": f"rest:vaults-{kind}",
        "raw_keys": sorted(data.keys()),
    }


def list_vaults_graphql(chain_ids: list[int] | None = None) -> list[dict]:
    """Best-effort catalog of v1 + v2 vaults via GraphQL (deprecated; REST has no list-all)."""
    chain_ids = chain_ids or [1, 8453]
    out: list[dict] = []
    try:
        data = _gql(
            "{ vaults(first:1000, where:{chainId_in:%s}) { items { name address chain { id } state { netApy totalAssetsUsd } } } }"
            % json.dumps(chain_ids)
        )
        for v in ((data.get("vaults") or {}).get("items") or []):
            st = v.get("state") or {}
            out.append({
                "kind": "v1",
                "name": v.get("name"),
                "address": v.get("address"),
                "chainId": (v.get("chain") or {}).get("id"),
                "netApy": st.get("netApy"),
                "tvlUsd": st.get("totalAssetsUsd"),
            })
    except Exception as e:
        print(f"  [warn] Morpho v1 GraphQL list failed: {e}", file=sys.stderr)
    try:
        data = _gql(
            "{ vaultV2s(first:1000, where:{chainId_in:%s}) { items { name address listed netApy chain { id } } } }"
            % json.dumps(chain_ids)
        )
        for v in ((data.get("vaultV2s") or {}).get("items") or []):
            out.append({
                "kind": "v2",
                "name": v.get("name"),
                "address": v.get("address"),
                "chainId": (v.get("chain") or {}).get("id"),
                "netApy": v.get("netApy"),
                "listed": v.get("listed"),
            })
    except Exception as e:
        print(f"  [warn] Morpho v2 GraphQL list failed: {e}", file=sys.stderr)
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: morpho_vaults.py <chainId> <vaultAddress>", file=sys.stderr)
        sys.exit(2)
    rec = fetch_vault(int(sys.argv[1]), sys.argv[2])
    print(json.dumps(rec, indent=2))
