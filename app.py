import streamlit as st
import networkx as nx
from pyvis.network import Network
import random
import streamlit.components.v1 as components
import os

# Seite konfigurieren
st.set_page_config(layout="wide", page_title="Internet Map Simulator", page_icon="🕸️")

st.title("🕸️ Das Internet: Ein dezentrales Netz")
st.markdown("""
Das Internet hat keinen "Chef" und keine feste Form. Es ist ein riesiges Geflecht aus Knotenpunkten.
Hier simulieren wir ein solches Netzwerk. **Du kannst in die Grafik hineinzoomen und die Knoten mit der Maus herumziehen!**
""")

# --- Sidebar Einstellungen ---
st.sidebar.header("Netzwerk Parameter")
num_nodes = st.sidebar.slider("Anzahl der Knoten (Server/Router)", 20, 100, 50)
connection_probability = st.sidebar.slider("Vernetzungsgrad (Chaos-Faktor)", 1, 5, 2)

if st.sidebar.button("🔀 Neues Netzwerk generieren"):
    st.session_state['seed'] = random.randint(1, 1000)

if 'seed' not in st.session_state:
    st.session_state['seed'] = 42

# --- Graph Logik ---

def create_internet_graph(nodes, connections, seed):
    """
    Erstellt ein 'Barabási-Albert' Netzwerk. 
    Das ist ein mathematisches Modell, das dem echten Internet sehr ähnlich ist 
    (einige wenige große Hubs, viele kleine Endpunkte).
    """
    # Zufallsgenerator fixieren für reproduzierbare Ergebnisse
    random.seed(seed)
    
    # Erstellt das mathematische Modell
    # n = Anzahl Knoten, m = Anzahl Verbindungen pro neuem Knoten
    G = nx.barabasi_albert_graph(n=nodes, m=connections, seed=seed)
    return G

def visualize_network(G, start_node=None, end_node=None):
    """
    Wandelt das NetworkX Objekt in eine interaktive HTML Pyvis Grafik um.
    """
    # Pyvis Netzwerk erstellen
    net = Network(height="600px", width="100%", bgcolor="#0E1117", font_color="white")
    
    # Physics Engine einstellen (macht es "beweglich" und organisch wie auf deinem Bild)
    net.force_atlas_2based()
    
    # Pfad berechnen (wenn Start und Ende gesetzt sind)
    path = []
    path_edges = []
    if start_node is not None and end_node is not None:
        try:
            path = nx.shortest_path(G, source=start_node, target=end_node)
            # Kanten im Pfad identifizieren für Färbung
            path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]
            path_edges += [(path[i+1], path[i]) for i in range(len(path)-1)] # Beide Richtungen
        except:
            pass # Kein Pfad gefunden

    # Daten von NetworkX zu Pyvis übertragen und stylen
    for node in G.nodes():
        # Standard Aussehen
        color = "#97c2fc" # Blau (Standard Router)
        size = 10
        title = f"Router ID: {node}"
        label = str(node)
        shape = "dot"
        
        # Grad des Knotens berechnen (wie viele Verbindungen?)
        degree = len(list(G.neighbors(node)))
        size = 10 + (degree * 2) # Wichtige Knoten sind größer
        
        # Spezielle Färbung für Pfad
        if node in path:
            color = "#ffff00" # Gelb (Der Weg)
        
        # Start und Ziel hervorheben
        if node == start_node:
            color = "#00ff00" # Grün (Start / Du)
            size = 30
            shape = "star"
            label = "DU (Start)"
        elif node == end_node:
            color = "#ff0000" # Rot (Server / Ziel)
            size = 30
            shape = "database" # Sieht aus wie ein Server
            label = "SERVER (Ziel)"

        net.add_node(node, label=label, title=title, color=color, size=size, shape=shape)

    # Kanten hinzufügen
    for edge in G.edges():
        color = "rgba(100, 100, 100, 0.3)" # Transparente graue Linien
        width = 1
        
        # Wenn diese Kante Teil des aktiven Pfades ist
        if (edge[0], edge[1]) in path_edges or (edge[1], edge[0]) in path_edges:
            color = "#ffff00" # Gelb leuchtend
            width = 4
            
        net.add_edge(edge[0], edge[1], color=color, width=width)

    # Optionen für Interaktion
    net.set_options("""
    var options = {
      "physics": {
        "forceAtlas2Based": {
          "gravitationalConstant": -50,
          "springLength": 100,
          "springConstant": 0.08
        },
        "minVelocity": 0.75,
        "solver": "forceAtlas2Based"
      }
    }
    """)
    
    # Als HTML Datei speichern und einlesen
    path_html = "internet_graph.html"
    net.save_graph(path_html)
    return path_html

# --- Hauptteil der App ---

col1, col2 = st.columns([3, 1])

# 1. Netzwerk erstellen
G = create_internet_graph(num_nodes, connection_probability, st.session_state['seed'])

# 2. Simulation Logik
start_node = None
end_node = None
path_len = 0

with col2:
    st.subheader("📡 Simulation")
    st.write("Sende Daten durch dieses Wirrwarr.")
    
    # Wähle zufälligen Start und Ziel Punkt aus den existierenden Knoten
    all_nodes = list(G.nodes())
    
    if st.button("🚀 Route berechnen"):
        if len(all_nodes) > 1:
            start_node = 0 # Wir nehmen immer Knoten 0 als Start (oder random.choice(all_nodes))
            end_node = random.choice([n for n in all_nodes if n != start_node])
            
            # Berechne Distanz für Info-Box
            try:
                path_len = nx.shortest_path_length(G, start_node, end_node)
                st.success(f"Weg gefunden! Das Paket muss über {path_len} Router springen (Hops).")
            except:
                st.error("Kein Weg möglich (Isolierter Knoten).")
    
    st.info("""
    **Legende:**
    - 🟢 **Stern:** Dein Computer
    - 🔴 **Tonne:** Der Server (Ziel)
    - 🟡 **Gelbe Linie:** Der Weg des Pakets
    - 🔵 **Blaue Punkte:** Router im Internet
    """)
    
    st.markdown("---")
    st.caption("Das Modell basiert auf dem 'Barabási–Albert'-Algorithmus, der scalen-freie Netzwerke generiert – genau wie das echte Internet strukturiert ist.")

# 3. Visualisierung
with col1:
    html_file = visualize_network(G, start_node, end_node)
    
    # HTML Datei in Streamlit anzeigen
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
        
    # Rendern des HTMLs (Höhe anpassen)
    components.html(html_content, height=620, scrolling=False)
    
    # Cleanup (Datei löschen, damit es sauber bleibt)
    if os.path.exists(html_file):
        os.remove(html_file)
