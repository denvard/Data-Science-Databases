#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
@author: dennis
last update sep 14 2025
"""

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

#Daten einlesen
studenten_df = pd.read_csv('studenten.csv', sep=';')
kurse_df = pd.read_csv('studenten_kurse.csv', sep=';')

#Duplikate und fehlende Werte entfernen
studenten_df.drop_duplicates(subset=['Matrikelnummer'], inplace=True)
studenten_df.dropna(inplace=True)
kurse_df.drop_duplicates(inplace=True) 
kurse_df.dropna(inplace=True) 

#Graph (Datenbank) - Modellierung
G = nx.Graph()

#Knoten für Studierende hinzufügen. ACHTUNG Startsemester ist das Semester in dem der Student das Studium begonnnen hat!
for index, row in studenten_df.iterrows():
    G.add_node(row['Matrikelnummer'], type='student', name=row['Name'], studiengang=row['Studiengang'], startsemester=row['Startsemester'])

#Knoten für Kurse und Semester hinzufügen
for index, row in kurse_df.iterrows():
    matrikel = row['Matrikelnummer']
    kurs = row['Kurs']
    semester = row['Semester']
    
    #Knoten für Kurs und Semester, falls noch nicht vorhanden
    if not G.has_node(kurs):
        G.add_node(kurs, type='kurs', name=kurs)
    if not G.has_node(semester):
        G.add_node(semester, type='semester', name=semester)
    
    #Kanten hinzufügen. ACHTUNG Semester ist hier das Semester, in dem der Kurs gestartet wurde!
    if G.has_node(matrikel): # Überprüfen, ob Matrikelnummer im Studenten-DF existiert
        G.add_edge(matrikel, kurs, relationship='nimmt_teil_an', semester=semester)
        G.add_edge(matrikel, semester, relationship='begonnen_im_semester')

#Visualisierung des Graphen für einen Studiengang
def visualize_graph_by_studiengang(graph, studiengang_name):
    """
    Visualisiert einen Sub-Graphen für einen bestimmten Studiengang.
    """
    #Filtern der Knoten für den Sub-Graphen
    student_nodes = [n for n, d in graph.nodes(data=True) if d.get('type') == 'student' and d.get('studiengang') == studiengang_name]
    
    #Finde alle verbundenen Kurs- und Semester-Knoten
    related_nodes = set(student_nodes)
    for student_node in student_nodes:
        for neighbor in graph.neighbors(student_node):
            related_nodes.add(neighbor)

    #Erstellung des Sub-Graphe
    subgraph = graph.subgraph(related_nodes)
    
    #Farben für die Knoten festlegen
    node_colors = []
    for node in subgraph.nodes():
        node_type = subgraph.nodes[node]['type']
        if node_type == 'student':
            node_colors.append('blue')
        elif node_type == 'kurs':
            node_colors.append('green')
        elif node_type == 'semester':
            node_colors.append('orange')
        else:
            node_colors.append('gray')

    #Labels für die Knoten erstellen
    labels = {n: d.get('name', n) for n, d in subgraph.nodes(data=True)}
    
    plt.figure(figsize=(15, 12))
    pos = nx.spring_layout(subgraph, k=0.5, iterations=20) 
    
    nx.draw_networkx_nodes(subgraph, pos, node_color=node_colors, node_size=1500)
    nx.draw_networkx_labels(subgraph, pos, labels=labels)
    nx.draw_networkx_edges(subgraph, pos, width=1.5, alpha=0.7, edge_color='black')
    
    plt.title(f"Soziales Netzwerk für den Studiengang '{studiengang_name}'", fontsize=18)
    plt.axis('off')
    plt.show()



# Visualisierung für einen spezifischen Kurs und Semester
def visualize_course_by_semester(graph, course_name, semester_name):
    """
    Visualisiert alle Studierenden, die einen bestimmten Kurs in einem bestimmten Semester belegen.
    """
    #Finde die Matrikelnummern der Studierenden, die den Kurs im angegebenen Semester belegen
    relevant_student_nodes = set()
    for u, v, data in graph.edges(data=True):
        if data.get('relationship') == 'nimmt_teil_an' and data.get('semester') == semester_name and (u == course_name or v == course_name):
            if graph.nodes[u]['type'] == 'student': #Der Knoten, der kein Kurs-Knoten ist, muss der Student sein
                relevant_student_nodes.add(u)
            elif graph.nodes[v]['type'] == 'student':
                relevant_student_nodes.add(v)
    
    #Knoten und Kanten für den Sub-Graphen auswählen
    nodes_to_draw = relevant_student_nodes.copy()
    if graph.has_node(course_name):
        nodes_to_draw.add(course_name)
    if graph.has_node(semester_name):
        nodes_to_draw.add(semester_name)
    
    #Erstellung des Sub-Graphen
    subgraph = graph.subgraph(nodes_to_draw)
    
    #Farben und Labels für die Knoten festlegen
    node_colors = []
    labels = {}
    for node in subgraph.nodes():
        node_type = subgraph.nodes[node]['type']
        if node_type == 'student':
            node_colors.append('blue')
            labels[node] = subgraph.nodes[node].get('name', 'N/A')
        elif node_type == 'kurs':
            node_colors.append('green')
            labels[node] = subgraph.nodes[node].get('name', 'N/A')
        elif node_type == 'semester':
            node_colors.append('orange')
            labels[node] = subgraph.nodes[node].get('name', 'N/A')

    plt.figure(figsize=(12, 10))
    pos = nx.spring_layout(subgraph, k=0.5, iterations=50)
    
    nx.draw_networkx_nodes(subgraph, pos, node_color=node_colors, node_size=1200)
    nx.draw_networkx_labels(subgraph, pos, labels=labels) 
    nx.draw_networkx_edges(subgraph, pos, width=1.5, alpha=0.7, edge_color='black')
    
    plt.title(f"Studierende im Kurs '{course_name}' im Semester '{semester_name}'", fontsize=16)
    plt.axis('off')
    plt.show()


#Abfrage aller Informationen eines Studenten anhand der Matrikelnummer 
def get_student_info(graph, matrikelnummer):
    """
    Fragt alle Informationen für eine gegebene Matrikelnummer ab.
    Gibt die persönlichen Daten sowie eine Liste der belegten Kurse und Semester zurück.
    """
    if not graph.has_node(matrikelnummer) or graph.nodes[matrikelnummer]['type'] != 'student':
        return "Student nicht im Graphen gefunden."

    #Informationen des Studenten-Knotens auslesen
    student_data = graph.nodes[matrikelnummer]
    student_info = {
        'Matrikelnummer': matrikelnummer,
        'Name': student_data.get('name'),
        'Studiengang': student_data.get('studiengang'),
        'Startsemester': student_data.get('startsemester'),
        'Belegte Kurse': []
    }

    #Kanten des Studenten-Knotens durchlaufen
    for neighbor, data in graph[matrikelnummer].items():
        if graph.nodes[neighbor]['type'] == 'kurs':
            edge_data = graph.get_edge_data(matrikelnummer, neighbor)
            semester = edge_data.get('semester') if edge_data else "N/A"
            student_info['Belegte Kurse'].append({
                'Kurs': graph.nodes[neighbor]['name'],
                'Semester': semester
            })
    
    return student_info

#Beispielabfrge des Studenten mit Matrikelnummer IU162120 
matrikelnummer_abfrage = 'IU162120'
alle_infos = get_student_info(G, matrikelnummer_abfrage)

print(f"Informationen für Matrikelnummer {alle_infos['Matrikelnummer']}:")
print(f"Name: {alle_infos['Name']}")
print(f"Studiengang: {alle_infos['Studiengang']}")
print(f"Startsemester: {alle_infos['Startsemester']}")
print("Belegte Kurse:")
for kurs_info in alle_infos['Belegte Kurse']:
   print(f"  - {kurs_info['Kurs']} (Semester: {kurs_info['Semester']})")


#Visualisierung der Studenten im Studiengang Data Science (Plots sind nicht eindeutig und können in der Ausgabe variieren)
visualize_graph_by_studiengang(G, 'Data Science')

#Visualisierung für den Kurs 'Statistik' im 'WS22'. (Plots sind nicht eindeutig und können in der Ausgabe variieren)
visualize_course_by_semester(G, 'Statistik', 'WS22')

"""
#Ausgabe der Knoten
students = [n for n, d in G.nodes(data=True) if d['type'] == 'student']
kurse = [n for n, d in G.nodes(data=True) if d['type'] == 'kurs']
semester = [n for n, d in G.nodes(data=True) if d['type'] == 'semester']

print("Studenten-Knoten:", students)
print("Kurs-Knoten:", kurse)
print("Semester-Knoten:", semester)
"""

