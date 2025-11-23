import ipaddress
from functools import lru_cache

import pandas as pd
import streamlit as st

from config.paths import geolite2_city, geolite2_asn

try:
    import geoip2.database
except ImportError:
    geoip2 = None


@st.cache_resource
def _get_readers():
    """Create GeoLite2 readers once per session."""
    if geoip2 is None:
        return None, None

    city_reader = None
    asn_reader = None

    try:
        city_reader = geoip2.database.Reader(geolite2_city)
    except Exception:
        pass

    try:
        asn_reader = geoip2.database.Reader(geolite2_asn)
    except Exception:
        pass

    return city_reader, asn_reader


def _is_public_ip(ip: str) -> bool:
    try:
        return ipaddress.ip_address(ip).is_global
    except Exception:
        return False


@lru_cache(maxsize=100_000)
def lookup_ip(ip: str):
    """Return geo + ASN info for an IP, cached."""
    if not ip or not _is_public_ip(ip):
        return {
            "country": None,
            "city": None,
            "latitude": None,
            "longitude": None,
            "asn": None,
            "asn_org": None,
        }

    city_reader, asn_reader = _get_readers()
    if city_reader is None and asn_reader is None:
        return {
            "country": None,
            "city": None,
            "latitude": None,
            "longitude": None,
            "asn": None,
            "asn_org": None,
        }

    country = city = lat = lon = asn = org = None

    try:
        if city_reader is not None:
            resp = city_reader.city(ip)
            country = resp.country.iso_code
            city = resp.city.name
            lat = resp.location.latitude
            lon = resp.location.longitude
    except Exception:
        pass

    try:
        if asn_reader is not None:
            aresp = asn_reader.asn(ip)
            asn = aresp.autonomous_system_number
            org = aresp.autonomous_system_organization
    except Exception:
        pass

    return {
        "country": country,
        "city": city,
        "latitude": lat,
        "longitude": lon,
        "asn": asn,
        "asn_org": org,
    }


def enrich_with_geo(df: pd.DataFrame, src_col: str = "src_ip") -> pd.DataFrame:
    """
    Add country / lat / lon / ASN columns using GeoLite2.
    Does NOT hit the network, only local mmdbs.
    """
    if df.empty or src_col not in df.columns:
        return df

    # Do not overwrite if already present
    needed_cols = ["country", "city", "Lat", "Long", "asn", "asn_org"]
    if all(c in df.columns for c in needed_cols):
        return df

    ips = df[src_col].astype(str).fillna("").unique()
    records = {ip: lookup_ip(ip) for ip in ips}

    geo_df = pd.DataFrame.from_dict(records, orient="index")
    geo_df.index.name = src_col
    geo_df = geo_df.reset_index()

    # Align column names with rest of dashboard
    geo_df.rename(
        columns={"latitude": "Lat", "longitude": "Long"},
        inplace=True,
    )

    out = df.merge(geo_df, on=src_col, how="left")
    return out
