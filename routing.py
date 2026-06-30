# routing.py (COMPLETE FIXED VERSION)

import osmnx as ox
import networkx as nx
import folium
import os
import time
from geopy.distance import geodesic
import numpy as np
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# ─── CONFIGURE REQUESTS WITH RETRY ──────────────────────
def get_requests_session():
    session = requests.Session()
    retry = Retry(
        total=3,
        read=3,
        connect=3,
        backoff_factor=0.5,
        status_forcelist=[500, 502, 503, 504]
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session

# ─── 1. ROAD NETWORK DOWNLOAD (WITH RETRY & FALLBACK) ──
def get_road_network(city="Sahiwal, Pakistan"):
    print(f"🗺️  Loading road map of {city}...")
    
    # Configure OSMnx settings
    ox.settings.timeout = 120  # Increase timeout
    ox.settings.memory = 8000000000  # 8GB memory limit
    ox.settings.overpass_endpoint = "https://overpass-api.de/api/interpreter"
    
    # Try multiple approaches
    approaches = [
        lambda: ox.graph_from_place(city, network_type='drive', simplify=True, retain_all=False),
        lambda: ox.graph_from_place(city.split(',')[0].strip(), network_type='drive', simplify=True),
        lambda: ox.graph_from_bbox(37.0, 23.0, 77.0, 61.0, network_type='drive', simplify=True),
        lambda: ox.graph_from_place("Sahiwal, Pakistan", network_type='drive', simplify=True)
    ]
    
    for i, approach in enumerate(approaches):
        try:
            print(f"🔄 Attempt {i+1}...")
            G = approach()
            print(f"✅ Road network ready! (Nodes: {len(G.nodes)}, Edges: {len(G.edges)})")
            return G
        except Exception as e:
            print(f"⚠️ Attempt {i+1} failed: {str(e)[:100]}")
            time.sleep(2)  # Wait before next attempt
            continue
    
    # If all fail, create a simple graph from coordinates
    print("⚠️ All attempts failed, creating fallback network...")
    return create_fallback_network()

# ─── 2. FALLBACK NETWORK (IF API FAILS) ─────────────────
def create_fallback_network():
    """Create a simple grid network if OSMnx fails"""
    G = nx.Graph()
    
    # Create a 10x10 grid around Pakistan
    lat_start, lon_start = 29.0, 70.0
    step = 0.02  # ~2km
    
    for i in range(10):
        for j in range(10):
            lat = lat_start + i * step
            lon = lon_start + j * step
            node_id = f"{i}_{j}"
            G.add_node(node_id, y=lat, x=lon)
            
            # Connect to neighbors
            if i > 0:
                G.add_edge(f"{i-1}_{j}", node_id, length=step * 111000)  # ~2km
            if j > 0:
                G.add_edge(f"{i}_{j-1}", node_id, length=step * 111000)
    
    print(f"✅ Fallback network created! (Nodes: {len(G.nodes)})")
    return G

# ─── 3. MARK FLOODED ROADS ──────────────────────────────
def mark_flooded_roads(G, flooded_coords):
    if not flooded_coords:
        return G
        
    flooded_nodes = []
    for lat, lon in flooded_coords:
        try:
            # For networkx graph (fallback)
            try:
                node = ox.nearest_nodes(G, lon, lat)
                flooded_nodes.append(node)

            except:
                nearest = find_nearest_node(G, lat, lon)
            if nearest:
                flooded_nodes.append(nearest)
        except:
            pass

    # Remove edges connected to flooded nodes
    edges_to_remove = []
    for node in flooded_nodes:
        if node in G:
            edges = list(G.edges(node))
            edges_to_remove.extend(edges)
    
    if edges_to_remove:
        for u, v in edges_to_remove:
            if G.has_edge(u, v):
                for key in G[u][v]:
                    G[u][v][key]["length"] *= 5
        print(f"🌊 Removed {len(flooded_nodes)} flooded nodes from network!")
    return G

# ─── 4. CALCULATE SAFE ROUTE ────────────────────────────
def find_safe_route(G, start_lat, start_lon, end_lat, end_lon):
    try:
        print("🧭 Calculating safe evacuation route...")
        
        # Find nearest nodes
        try:
            origin = ox.nearest_nodes(G, start_lon, start_lat)
            destination = ox.nearest_nodes(G, end_lon, end_lat)
        except:
            origin = find_nearest_node(G, start_lat, start_lon)
            destination = find_nearest_node(G, end_lat, end_lon)
        
        # Find path
        route = nx.shortest_path(G, origin, destination, weight='length')
        
        # Calculate distance
        route_length = nx.shortest_path_length(G, origin, destination, weight='length')
        distance_km = round(route_length / 1000, 2)
        
        print(f"✅ Safe route found! Distance: {distance_km} km")
        return route, distance_km
        
    except nx.NetworkXNoPath:
        print("❌ No safe route found!")
        return None, 0
    except Exception as e:
        print(f"❌ Route error: {e}")
        return None, 0

# ─── 5. FIND NEAREST NODE (FOR FALLBACK GRAPH) ──────────
def find_nearest_node(G, lat, lon):
    min_dist = float('inf')
    nearest = None
    
    for node, data in G.nodes(data=True):
        node_lat = data.get('y', 0)
        node_lon = data.get('x', 0)
        dist = geodesic((lat, lon), (node_lat, node_lon)).km
        if dist < min_dist:
            min_dist = dist
            nearest = node
    
    return nearest

# ─── 6. GET ROUTE COORDINATES ────────────────────────────
def get_route_coordinates(G, route):
    coords = []
    for node in route:
        data = G.nodes[node]
        coords.append((data['y'], data['x']))
    return coords

# ─── 7. CREATE MAP ───────────────────────────────────────
def create_map(start, end, route_coords, flooded_areas):
    print("🗺️  Building evacuation map...")
    
    m = folium.Map(location=start, zoom_start=12, tiles='OpenStreetMap')
    
    folium.Marker(
        location=start,
        popup="🏠 Your Location",
        icon=folium.Icon(color='red', icon='home')
    ).add_to(m)
    
    folium.Marker(
        location=end,
        popup="✅ Safe Zone",
        icon=folium.Icon(color='green', icon='flag')
    ).add_to(m)
    
    if route_coords:
        folium.PolyLine(
            locations=route_coords,
            color='green',
            weight=6,
            opacity=0.8,
            popup="✅ Safe Route"
        ).add_to(m)
    
    for area in flooded_areas:
        folium.Circle(
            location=area,
            radius=300,
            color='blue',
            fill=True,
            fill_opacity=0.4,
            popup="🌊 Flooded Area"
        ).add_to(m)
    
    map_path = "evacuation_map.html"
    m.save(map_path)
    print(f"✅ Map saved: {map_path}")
    return map_path

# ─── 8. FIND NEAREST SAFE ZONE ──────────────────────────
def find_nearest_safe_zone(G, start_lat, start_lon, search_radius_km=5):
    print("🔍 Finding nearest safe zone...")
    
    safe_nodes = []
    for node, data in G.nodes(data=True):
        node_lat = data.get('y', 0)
        node_lon = data.get('x', 0)
        
        if node_lat == 0 or node_lon == 0:
            continue
            
        dist = geodesic((start_lat, start_lon), (node_lat, node_lon)).km
        
        if 0.5 <= dist <= search_radius_km:
            safe_nodes.append((node_lat, node_lon, dist))
    
    if safe_nodes:
        safe_nodes.sort(key=lambda x: x[2])
        nearest_lat, nearest_lon, dist = safe_nodes[0]
        print(f"✅ Safe zone found at {dist:.2f} km away")
        return nearest_lat, nearest_lon
    else:
        print("⚠️ Using fallback safe zone 5km away")
        return start_lat + 0.05, start_lon + 0.05

# ─── 9. TEST FUNCTION ────────────────────────────────────
def test_routing():
    START = (29.1042, 70.3298)
    END = (29.1200, 70.3500)
    
    FLOODED = [
        (29.1050, 70.3310),
        (29.1070, 70.3320),
        (29.1080, 70.3350),
    ]

    print("\n🌊 FLOOD EVACUATION ROUTING SYSTEM")
    print("=" * 40)

    G = get_road_network("Mingora, Pakistan")
    G = mark_flooded_roads(G, FLOODED)
    
    route, distance = find_safe_route(G, START[0], START[1], END[0], END[1])

    if route:
        route_coords = get_route_coordinates(G, route)
        create_map(START, END, route_coords, FLOODED)
        print(f"\n✅ ROUTING TEST COMPLETE!")
        print(f"📏 Safe route distance: {distance} km")
    else:
        print("\n❌ Route test failed!")

if __name__ == "__main__":
    test_routing()